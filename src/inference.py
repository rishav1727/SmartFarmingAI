import os
import torch
import json
from PIL import Image
from torchvision import transforms

from src.consts import DEVICE, MODEL_DIR, IMAGE_SIZE
from src.model import get_model

class DiseasePredictor:
    def __init__(self, model_weights_path=None):
        import gc
        if os.environ.get("LOW_MEMORY_MODE", "1") == "1":
            torch.set_num_threads(min(4, os.cpu_count() or 2))
            
        self.device = DEVICE
        self.class_names = self._load_class_names()
        
        # Load model using the saved class size
        num_classes = len(self.class_names)
        if num_classes == 0:
            print("Warning: No class names found. Model will use default 38 classes.")
            num_classes = 38 # Default for PlantVillage if classes missing
            
        # Vision Transformer (ViT-B/16) - Core Research Architecture
        self.model = get_model(num_classes, self.device)
        self.model_type = "vit"
        
        # Determine weights path dynamically across candidates
        candidate_weights = []
        if model_weights_path:
            candidate_weights.append(model_weights_path)
        else:
            default_weight = os.path.join(MODEL_DIR, "best_model.pth")
            
            # Check for remote weights URL (e.g., GitHub Release assets, S3, custom CDN)
            github_release_url = "https://github.com/rishav1727/SmartFarmingAI/releases/download/v1.0-vit/best_model.pth"
            remote_url = os.environ.get("WEIGHTS_URL", github_release_url)
            needs_download = (not os.path.exists(default_weight)) or (os.path.getsize(default_weight) < 50 * 1024 * 1024)
            if needs_download:
                try:
                    import urllib.request
                    print(f"[inference] Pulling ViT-B/16 checkpoint from: {remote_url}...")
                    os.makedirs(MODEL_DIR, exist_ok=True)
                    tmp_weight = default_weight + ".tmp"
                    urllib.request.urlretrieve(remote_url, tmp_weight)
                    if os.path.exists(tmp_weight) and os.path.getsize(tmp_weight) >= 50 * 1024 * 1024:
                        os.replace(tmp_weight, default_weight)
                        print(f"[inference] Successfully downloaded weights to {default_weight}")
                    else:
                        print("[inference] Downloaded weights file was unexpectedly small; discarding.")
                        if os.path.exists(tmp_weight):
                            os.remove(tmp_weight)
                except Exception as e:
                    print(f"[inference] Remote weights download failed: {e}")

            # Check for Hugging Face model repository
            hf_repo = os.environ.get("HF_MODEL_REPO")
            if hf_repo and not os.path.exists(default_weight):
                try:
                    from huggingface_hub import hf_hub_download
                    token = os.environ.get("HF_TOKEN")
                    print(f"[inference] Pulling model checkpoint from Hugging Face: {hf_repo}...")
                    downloaded_path = hf_hub_download(repo_id=hf_repo, filename="best_model.pth", token=token)
                    candidate_weights.append(downloaded_path)
                except Exception as e:
                    print(f"[inference] Hugging Face Hub download failed: {e}")

            candidate_weights.extend([
                default_weight,
                os.path.join(MODEL_DIR, "best_model_qint8.pth"),
                os.path.join(MODEL_DIR, "best_model_fp16.pth"),
                os.path.join(MODEL_DIR, "best_model.pt"),
                os.path.join(MODEL_DIR, "crop_disease_model.pth"),
                os.path.join(MODEL_DIR, "model.pth")
            ])

        is_cloud = os.environ.get("LOW_MEMORY_MODE", "1") == "1"

        found_weights = False
        already_quantized = False
        for weight_file in candidate_weights:
            if os.path.exists(weight_file):
                try:
                    try:
                        loaded_obj = torch.load(weight_file, map_location=self.device, weights_only=True)
                    except Exception:
                        loaded_obj = torch.load(weight_file, map_location=self.device, weights_only=False)

                    # Handle TorchScript archive or checkpoint dict wrappers
                    if isinstance(loaded_obj, torch.jit.ScriptModule):
                        self.model = loaded_obj.to(self.device)
                        del loaded_obj
                        gc.collect()
                        print(f"[inference] Successfully loaded TorchScript ViT-B/16 from {weight_file}")
                        self.weights_loaded = True
                        found_weights = True
                        already_quantized = True
                        break

                    if isinstance(loaded_obj, dict) and "state_dict" in loaded_obj and not any(k.startswith("vit.") for k in loaded_obj.keys()):
                        state_dict = loaded_obj["state_dict"]
                    else:
                        state_dict = loaded_obj

                    is_quantized_ckpt = any(
                        ("._packed_params" in k or k.endswith(".scale") or k.endswith(".zero_point"))
                        for k in state_dict.keys()
                    )

                    if is_quantized_ckpt:
                        # Quantize architecture first so keys match packed quantized state_dict
                        self.model = torch.ao.quantization.quantize_dynamic(
                            self.model, {torch.nn.Linear}, dtype=torch.qint8
                        )
                        already_quantized = True
                    else:
                        # Convert FP16 tensors to FP32 before loading into standard FP32 model
                        state_dict = {
                            k: (v.float() if isinstance(v, torch.Tensor) and v.dtype == torch.float16 else v)
                            for k, v in state_dict.items()
                        }

                    try:
                        self.model.load_state_dict(state_dict)
                    except Exception:
                        self.model.load_state_dict(state_dict, strict=False)

                    del state_dict, loaded_obj
                    gc.collect()
                    print(f"[inference] Successfully loaded ViT-B/16 weights from {weight_file} (quantized_ckpt={is_quantized_ckpt})")
                    self.weights_loaded = True
                    found_weights = True
                    break
                except Exception as e:
                    print(f"Error loading weights from {weight_file}: {e}")

        if is_cloud and not already_quantized:
            try:
                self.model = torch.ao.quantization.quantize_dynamic(
                    self.model, {torch.nn.Linear}, dtype=torch.qint8
                )
            except Exception as q_err:
                print(f"[inference] Dynamic quantization notice: {q_err}")
                    
        if not found_weights:
            print("Notice: Running inference with base ViT-B/16 architecture.")
            self.weights_loaded = False

        self.model.eval()
        
        # Standard transformations for Vision Transformer (ViT-B/16)
        self.transform = transforms.Compose([
            transforms.Resize(256),              # Resize smaller edge to 256
            transforms.CenterCrop(IMAGE_SIZE),  # Take 224x224 square from center
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])

    def _load_class_names(self):
        class_names_path = os.path.join(MODEL_DIR, "class_names.json")
        if os.path.exists(class_names_path):
            with open(class_names_path, "r") as f:
                return json.load(f)
        return []

    def predict(self, image_path, save_heatmap=False, target_crop=None):
        try:
            return self._predict_internal(image_path, save_heatmap=save_heatmap, target_crop=target_crop)
        except Exception as e:
            if "CUDA" in str(e) or "cuda" in str(e):
                print(f"CUDA Exception caught during inference ({e}). Falling back to CPU execution.")
                self.device = torch.device("cpu")
                self.model = self.model.to(self.device)
                if hasattr(self, "mobilenet_classifier") and self.mobilenet_classifier:
                    self.mobilenet_classifier = self.mobilenet_classifier.to(self.device)
                return self._predict_internal(image_path, save_heatmap=save_heatmap, target_crop=target_crop)
            raise e

    def _has_plant_foliage(self, image, min_ratio=0.05):
        """Offline check for natural green plant foliage pixels."""
        try:
            import numpy as np
            small = image.resize((128, 128))
            arr = np.asarray(small, dtype=np.float32)
            r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
            foliage_mask = (g > r * 1.02) & (g > b * 1.12) & (g > 40.0) & ((g - b) > 12.0)
            foliage_ratio = float(foliage_mask.mean())
            return foliage_ratio >= min_ratio
        except Exception:
            return False

    def _screen_non_plant(self, image):
        """
        Screen an image using MobileNetV3-Small (ImageNet-1K, offline categories)
        to reject non-plant photos (people, selfies, indoor objects, vehicles, pets, etc.)
        even when green backgrounds or clothing are present.
        Returns (is_non_plant: bool, detected_object: Optional[str]).
        """
        import torchvision.models as models

        if not hasattr(self, "mobilenet_classifier") or self.mobilenet_classifier is None:
            weights = models.MobileNet_V3_Small_Weights.IMAGENET1K_V1
            self.mobilenet_weights = weights
            self.mobilenet_classifier = models.mobilenet_v3_small(weights=weights).to(self.device)
            self.mobilenet_classifier.eval()
            self.imagenet_classes = list(weights.meta["categories"])
            self.mobilenet_transform = weights.transforms()

        input_tensor = self.mobilenet_transform(image).unsqueeze(0).to(self.device)
        with torch.inference_mode():
            mn_out = self.mobilenet_classifier(input_tensor)
            mn_prob = torch.nn.functional.softmax(mn_out[0], dim=0)
            mn_top_prob, mn_top_catids = torch.topk(mn_prob, 5)

        leaf_plant_classes = {
            "head cabbage", "broccoli", "cauliflower", "zucchini",
            "spaghetti squash", "acorn squash", "butternut squash",
            "cucumber", "artichoke", "cardoon", "bell pepper",
            "fig", "custard apple", "granny smith",
            "corn", "acorn", "buckeye", "ear", "earthstar",
        }
        leaf_insect_classes = {
            "leaf beetle", "lacewing", "mantis", "grasshopper", "cricket",
            "walking stick", "cabbage butterfly", "monarch", "admiral",
            "lycaenid", "sulphur butterfly", "ringlet", "cicada",
            "leafhopper", "dragonfly", "damselfly", "snail", "slug", "ladybug",
        }

        top5_pairs = []
        for prob, cid in zip(mn_top_prob, mn_top_catids):
            idx = int(cid.item())
            lbl = self.imagenet_classes[idx].strip() if idx < len(self.imagenet_classes) else ""
            top5_pairs.append((lbl.lower(), float(prob.item())))

        detected_object = self.imagenet_classes[int(mn_top_catids[0].item())].strip()
        top1_label, top1_prob = top5_pairs[0]

        # Guard against human ear / non-green close-ups matching ImageNet "ear" (corn ear)
        if top1_label == "ear" and not self._has_plant_foliage(image, min_ratio=0.05):
            return True, detected_object

        plant_prob_sum = sum(p for lbl, p in top5_pairs if lbl in leaf_plant_classes)
        insect_prob_sum = sum(p for lbl, p in top5_pairs if lbl in leaf_insect_classes)

        if top1_label in leaf_plant_classes:
            return False, detected_object
        if (
            top1_label in leaf_insect_classes
            and (plant_prob_sum + insect_prob_sum) >= 0.25
            and self._has_plant_foliage(image, min_ratio=0.20)
        ):
            return False, detected_object

        return True, detected_object

    def _predict_internal(self, image_path, save_heatmap=False, target_crop=None):
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
            
        image = Image.open(image_path)
        from PIL import ImageOps
        image = ImageOps.exif_transpose(image).convert("RGB")

        
        # Target crop index filtering for high-precision targeted inference
        crop_indices = []
        if target_crop and target_crop.lower() not in ["all", "none", ""]:
            clean_crop = target_crop.lower().strip()
            aliases = {
                "corn": ["corn"],
                "pepper": ["pepper"],
                "cherry": ["cherry"],
                "orange": ["orange"],
                "citrus": ["orange"],
                "squash": ["squash"],
                "soybean": ["soybean"]
            }
            search_terms = aliases.get(clean_crop, [clean_crop])
            
            for idx, cname in enumerate(self.class_names):
                cname_lower = cname.lower().replace("_", " ")
                if any(term in cname_lower for term in search_terms):
                    crop_indices.append(idx)

        # Adaptive views for Vision Transformer
        is_cloud = os.environ.get("LOW_MEMORY_MODE", "1") == "1"
        
        if is_cloud:
            views = {
                "Standard": transforms.Compose([
                    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
                    transforms.ToTensor(),
                    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
                ]),
                "Center-Zoom": transforms.Compose([
                    transforms.Resize(256),
                    transforms.CenterCrop(IMAGE_SIZE),
                    transforms.ToTensor(),
                    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
                ])
            }
        else:
            views = {
                "Standard (Full Image)": transforms.Compose([
                    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
                    transforms.ToTensor(),
                    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
                ]),
                "Center-Zoom": transforms.Compose([
                    transforms.Resize(256),
                    transforms.CenterCrop(IMAGE_SIZE),
                    transforms.ToTensor(),
                    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
                ]),
                "Deep-Center-Zoom": transforms.Compose([
                    transforms.Resize(450),
                    transforms.CenterCrop(IMAGE_SIZE),
                    transforms.ToTensor(),
                    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
                ]),
                "Macro-Center-Zoom": transforms.Compose([
                    transforms.Resize(650),
                    transforms.CenterCrop(IMAGE_SIZE),
                    transforms.ToTensor(),
                    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
                ])
            }

            scale_transform = transforms.Resize(500)
            scaled_img = scale_transform(image)
            five_crop = transforms.FiveCrop(IMAGE_SIZE)(scaled_img)
            crop_names = ["Top-Left", "Top-Right", "Bottom-Left", "Bottom-Right", "Center"]
            to_tensor_norm = transforms.Compose([
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
            ])
            for crop_name, crop_img in zip(crop_names, five_crop):
                views[f"Localized Patch ({crop_name})"] = transforms.Lambda(lambda img, c=crop_img: to_tensor_norm(c))
        
        best_result = None
        highest_conf = -1.0
        winning_tensor = None
        winning_view = None
        winning_logits = None
        winning_probs = None
        winning_energy = 0.0
        best_top3 = []
        best_top3_catids = None

        view_names = list(views.keys())
        view_tensors = [transform(image) for transform in views.values()]
        batch_tensor = torch.stack(view_tensors, dim=0).to(self.device).float()

        with torch.inference_mode():
            batch_outputs = self.model(batch_tensor)

            for idx, view_name in enumerate(view_names):
                logits = batch_outputs[idx]

                if crop_indices:
                    masked_logits = logits.clone()
                    mask = torch.ones_like(logits, dtype=torch.bool)
                    mask[crop_indices] = False
                    masked_logits[mask] = -1e9
                    probabilities = torch.nn.functional.softmax(masked_logits, dim=0)
                else:
                    probabilities = torch.nn.functional.softmax(logits, dim=0)

                temperature = 1.0
                energy_score = -temperature * torch.logsumexp(logits / temperature, dim=0).item()

                k = min(3, len(crop_indices)) if crop_indices else 3
                top3_probs, top3_catids = torch.topk(probabilities, k)
                conf = top3_probs[0].item() * 100

                if conf > highest_conf:
                    highest_conf = conf
                    winning_tensor = batch_tensor[idx:idx + 1]
                    winning_view = view_name
                    winning_logits = logits
                    winning_probs = (top3_probs, top3_catids)
                    winning_energy = energy_score

        if winning_probs is not None:
            top3_probs, top3_catids = winning_probs
            best_top3_catids = top3_catids
            best_top3 = []
            for p, cid in zip(top3_probs, top3_catids):
                label = self.class_names[cid.item()] if self.class_names else f"ID_{cid.item()}"
                best_top3.append({"disease": label, "confidence": round(p.item() * 100, 2)})

            prediction_label = best_top3[0]["disease"]

            # Dual-Layer Out-of-Distribution & Non-Plant Rejection System
            detected_object = None
            is_non_plant = False
            screener_ok = False
            has_foliage = self._has_plant_foliage(image)

            ENABLE_OOD = os.environ.get("ENABLE_OOD_FILTER", "1") == "1"
            if ENABLE_OOD:
                try:
                    is_non_plant, detected_object = self._screen_non_plant(image)
                    screener_ok = True
                except Exception as e:
                    print("General object pre-screener error:", e)

            if screener_ok:
                is_ood = is_non_plant or (not has_foliage and winning_energy > 23.0)
            elif ENABLE_OOD:
                is_ood = (not has_foliage) or (winning_energy > 23.0)
            else:
                is_ood = (not has_foliage) and (winning_energy > 23.0)

            if is_ood:
                if detected_object:
                    prediction_label = f"Non-Plant Detected: {detected_object.title()} (Not a Crop Leaf)"
                else:
                    prediction_label = "Non-Plant Detected (Not a Crop Leaf)"
                best_top3 = []

            best_result = {
                "disease": prediction_label,
                "confidence": 0.0 if is_ood else round(highest_conf, 2),
                "view_used": winning_view,
                "catid": int(best_top3_catids[0].item() if hasattr(best_top3_catids[0], "item") else best_top3_catids[0]),
                "top3": best_top3,
                "energy_score": round(winning_energy, 2),
                "is_ood": is_ood,
                "low_confidence": (not is_ood) and (highest_conf < 52.0),
                "detected_object": detected_object
            }

        if save_heatmap and best_result and not best_result.get("is_ood"):
            try:
                from src.visualize import GradCAM, overlay_heatmap
                
                target_layer = self.model.vit.encoder.layers[-1]
                cam_engine = GradCAM(self.model, target_layer)
                
                cat_id = int(best_result["catid"]) if best_result and "catid" in best_result else None
                heatmap = cam_engine.generate_heatmap(winning_tensor, category_index=cat_id)
                vis_img = overlay_heatmap(image_path, heatmap)
                
                output_path = f"heatmap_{os.path.basename(image_path)}"
                vis_img.save(output_path, "JPEG")
                best_result["heatmap_path"] = output_path
            except Exception as cam_err:
                print(f"[inference] Grad-CAM generation skipped or failed ({cam_err}).")
                best_result["heatmap_path"] = None
        elif best_result:
            best_result["heatmap_path"] = None
            
        return best_result

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run inference on a single plant image")
    parser.add_argument("image_path", help="Path to the image to classify")
    parser.add_argument("--weights", help="Path to specific model weights file")
    parser.add_argument("--gradcam", action="store_true", help="Generate Grad-CAM heatmap")
    args = parser.parse_args()
    
    predictor = DiseasePredictor(model_weights_path=args.weights)
    result = predictor.predict(args.image_path, save_heatmap=args.gradcam)
    print(f"\nPrediction Results:")
    if result["is_ood"]:
        print(f"[WARNING]: Out-of-Distribution Safety Triggered!")
        print(f"    Confidence: <50% OR Energy Score: >0.0 (Actual Energy: {result.get('energy_score', 'N/A')})")
        if result.get("detected_object"):
             print(f"    Fallback Agent Identified Object As: '{result['detected_object']}'")
        else:
             print(f"    This image is highly anomalous. It is likely NOT a recognizable plant (e.g. a Cat, Dog, or blank space)!")
    print(f"Detected: {result['disease']}")
    
    print("\n--- Top 3 Match Probabilities ---")
    for i, match in enumerate(result['top3'], 1):
        print(f"  {i}. {match['disease']}: {match['confidence']}%")
        
    print(f"\nOOD Energy Score: {result.get('energy_score', 'N/A')} (Lower is better, >0.0 means Hallucination blocked)")
    print(f"Analysis Method: {result['view_used']}")
    if "heatmap_path" in result:
        print(f"Explanation saved to: {result['heatmap_path']}")
