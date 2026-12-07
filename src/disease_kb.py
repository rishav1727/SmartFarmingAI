"""
Comprehensive 38-class Plant Pathology Knowledge Base & Diagnostic Procedures.
Provides accurate, pathogen-specific diagnostic procedures, chemical/biological
controls, preventative measures, severity metadata, and spray dosage formulas
for offline, cached, and RAG-enriched advisory generation.
"""

from typing import Dict, Any


def _make_diagnostic_steps(
    inspection: str,
    differential: str,
    isolation: str,
    treatment: str,
    bio_support: str,
    followup: str,
) -> str:
    return (
        f"<b>Step 1 — Visual & Field Inspection:</b> {inspection}\n"
        f"<b>Step 2 — Differential Check & Stage Triage:</b> {differential}\n"
        f"<b>Step 3 — Immediate Isolation & Sanitation:</b> {isolation}\n"
        f"<b>Step 4 — Targeted Therapeutic Application:</b> {treatment}\n"
        f"<b>Step 5 — Biological & Canopy Support:</b> {bio_support}\n"
        f"<b>Step 6 — Day 7–14 Follow-Up Verification:</b> {followup}"
    )


def _make_healthy_entry(crop: str) -> Dict[str, Any]:
    return {
        "pathogen": "None — Healthy Foliage",
        "pathogen_type": "Healthy",
        "severity_level": "None (Healthy)",
        "recovery_timeline": "No recovery needed — maintain routine preventive scouting",
        "spray_formula": {
            "chemical_name": "No fungicide needed (Balanced NPK / Micronutrient foliar tonic optional)",
            "chemical_per_acre": 0,
            "chemical_unit": "g",
            "water_liters_per_acre": 150,
            "organic_name": "Preventive Neem Oil (1500 PPM) or Seaweed Extract",
            "organic_per_acre": 450,
            "organic_unit": "ml",
        },
        "overview_body": (
            f"<b>Plant Health Status:</b> Your <b>{crop}</b> leaf appears <b>healthy and vigorous</b> with normal chlorophyll coloration and intact lamina structure.\n\n"
            f"<b>Field Assessment:</b> No active fungal, bacterial, viral, or mite lesions were detected on the inspected foliage. "
            f"Do <b>not</b> apply unnecessary synthetic fungicides or bactericides; focus on preventive nutrition and weekly scouting."
        ),
        "diagnostic_procedure": _make_diagnostic_steps(
            f"Verify uniform deep-green leaf color across upper and lower surfaces of {crop} foliage, confirming absence of necrotic rings, water-soaked margins, or powdery coatings.",
            "Check both older lower leaves and new apical shoots to ensure early latent spots or underside pests (whiteflies/mites) are not present elsewhere on the plant.",
            "Keep canopy free of senescent yellowing bottom leaves and clear fallen weeds around the root zone to maintain hygiene.",
            "Skip synthetic chemical fungicides/pesticides. If micronutrient deficiency appears later, apply a light balanced <b>NPK 19:19:19 + micronutrients</b> foliar feed.",
            "Optionally mist <b>Neem Oil (3 ml/L)</b> or <b>Seaweed extract (2 ml/L)</b> every 15–20 days as a natural immunity and pest-deterrent shield.",
            "Re-scan representative leaves every 7–10 days, especially after unseasonal rain or sudden humidity spikes (>80% RH).",
        ),
        "chemical": (
            "<b>No Chemical Fungicide or Bactericide Required:</b>\n"
            "• Avoid unnecessary pesticide sprays on healthy foliage to preserve beneficial pollinators and soil microbes.\n"
            "• <b>Optional Maintenance Feed:</b> Foliar spray of balanced water-soluble <b>NPK 19:19:19 (5 g/L)</b> during active vegetative growth."
        ),
        "biological": (
            "<b>Preventive Bio-Immunity Protocol:</b>\n"
            "• <b>Bio-Shield:</b> Preventive <b>Neem Oil (3 ml/L)</b> spray every 20 days deters sap-sucking vectors.\n"
            "• <b>Soil Health:</b> Enrich root zone with <b>Trichoderma viride</b> (2 kg/acre mixed in compost) to boost systemic disease resistance."
        ),
        "preventative": (
            "<b>Ongoing Preventive Care:</b>\n"
            "• <b>Irrigation:</b> Maintain consistent morning drip irrigation; avoid wetting foliage late in the evening.\n"
            "• <b>Airflow & Scouting:</b> Keep rows weed-free and inspect leaf undersides weekly after rainfall."
        ),
        "advice": f"No disease detected on {crop}. Skip chemical sprays and continue balanced nutrition and weekly scouting.",
    }


def _disease_entry(
    crop: str,
    disease_label: str,
    pathogen: str,
    pathogen_type: str,
    severity: str,
    timeline: str,
    symptoms: str,
    differential: str,
    isolation: str,
    chemical_detail: str,
    biological_detail: str,
    preventative_detail: str,
    summary_advice: str,
    spray_formula: Dict[str, Any],
) -> Dict[str, Any]:
    return {
        "pathogen": pathogen,
        "pathogen_type": pathogen_type,
        "severity_level": severity,
        "recovery_timeline": timeline,
        "spray_formula": spray_formula,
        "overview_body": (
            f"<b>Pathogen & Disease Profile:</b> <b>{crop} — {disease_label}</b>, caused by <b>{pathogen}</b> ({pathogen_type}).\n\n"
            f"<b>Symptom & Yield Impact:</b> {symptoms} If left unmanaged under favorable weather, foliage damage and premature defoliation can cause <b>significant yield and quality loss</b>."
        ),
        "diagnostic_procedure": _make_diagnostic_steps(
            symptoms,
            differential,
            isolation,
            chemical_detail.replace("\n", " "),
            biological_detail.replace("\n", " "),
            f"Re-inspect new shoots and untreated upper leaves after <b>{timeline}</b>. Confirm lesion margins have dried and stopped expanding before tapering sprays.",
        ),
        "chemical": chemical_detail,
        "biological": biological_detail,
        "preventative": preventative_detail,
        "advice": summary_advice,
    }


DISEASE_KB: Dict[str, Dict[str, Any]] = {
    "Apple___Apple_scab": _disease_entry(
        crop="Apple",
        disease_label="Apple Scab",
        pathogen="Venturia inaequalis",
        pathogen_type="Fungal",
        severity="High",
        timeline="10–14 days with timely protectant & systemic spray rotation",
        symptoms="Velvety olive-green to dark brown/black lesions on upper and lower leaf surfaces; severely infected leaves curl, yellow, and drop early, while fruit develops corky scabs.",
        differential="Distinguish from Apple Black Rot (which shows purple-bordered 'frogeye' spots) and Cedar Apple Rust (bright orange pustules). Check Grad-CAM hotspots for irregular velvety olive spots.",
        isolation="Collect and compost/burn fallen overwintered leaves from the orchard floor and prune water sprouts blocking interior sunlight.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Protectant Spray:</b> Apply <b>Captan 50% WP (2.5 g/L)</b> or <b>Mancozeb 75% WP (2 g/L)</b> starting at green-tip to petal-fall.\n"
            "• <b>Systemic Curative Spray:</b> Apply <b>Myclobutanil 10% WP (0.5 g/L)</b> or <b>Difenoconazole 25% EC (0.5 ml/L)</b> within 72 hours of infection periods.\n"
            "• <b>Rotation Interval:</b> Alternate FRAC groups every <b>7–10 days</b> during wet spring weather."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Organic Fungicide:</b> Apply <b>Wettable Sulfur 80% WP (2.5 g/L)</b> or <b>Copper Octanoate</b> soap spray before rain events.\n"
            "• <b>Microbial Aid:</b> Apply <b>Urea 5%</b> to fallen autumn leaves to accelerate microbial decomposition of overwintering ascospores."
        ),
        preventative_detail=(
            "<b>Preventative & Orchard Hygiene:</b>\n"
            "• <b>Canopy Pruning:</b> Open the tree canopy each winter so leaves dry rapidly after dew or rain.\n"
            "• <b>Sanitation & Resistance:</b> Rake/shred leaf litter after leaf drop and favor scab-resistant apple cultivars."
        ),
        summary_advice="Apply Captan or Myclobutanil immediately during wet intervals, open tree canopy, and destroy fallen scabby leaves.",
        spray_formula={"chemical_name": "Captan 50% WP / Mancozeb", "chemical_per_acre": 500, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Wettable Sulfur 80% WP", "organic_per_acre": 500, "organic_unit": "g"},
    ),
    "Apple___Black_rot": _disease_entry(
        crop="Apple",
        disease_label="Black Rot (Frogeye Leaf Spot)",
        pathogen="Botryosphaeria obtusa",
        pathogen_type="Fungal",
        severity="High",
        timeline="14–21 days after pruning cankers and applying protectant sprays",
        symptoms="Circular brown leaf spots with distinct purple margins ('frogeye' pattern), bark cankers on limbs, and firm dark fruit rot showing concentric rings.",
        differential="Look for the classic purple-haloing around tan circular centers rather than diffuse olive-velvet scab spots; also inspect nearby twigs for sunken bark cankers.",
        isolation="Prune dead wood, fire-blight twigs, and cankered branches at least 15 cm below visible discoloration; remove all mummified fruit from trees.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Primary Fungicide:</b> Apply <b>Captan 50% WP (2.5 g/L)</b> or <b>Thiophanate-methyl 70% WP (1 g/L)</b> from silver-tip through cover sprays.\n"
            "• <b>Broad-Spectrum Option:</b> Rotate with <b>Pyraclostrobin + Boscalid</b> or <b>Mancozeb 75% WP (2 g/L)</b> every <b>10–14 days</b>."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Bio-Fungicide:</b> Spray <b>Bacillus subtilis (Serenade, 5 ml/L)</b> or <b>Trichoderma harzianum (5 g/L)</b> after pruning.\n"
            "• <b>Wound Protection:</b> Seal major pruning cuts cleanly and sanitize shears with 70% alcohol between trees."
        ),
        preventative_detail=(
            "<b>Preventative & Cultural Practices:</b>\n"
            "• <b>Mummy & Canker Removal:</b> Eliminating mummified fruit and dead bark removes primary spore inoculum.\n"
            "• <b>Avoid Stress:</b> Maintain adequate moisture and balanced potassium to prevent bark cracking."
        ),
        summary_advice="Prune out dead cankered wood and mummified apples, then protect foliage with Captan or Thiophanate-methyl.",
        spray_formula={"chemical_name": "Captan 50% WP", "chemical_per_acre": 500, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Bacillus subtilis Bio-Fungicide", "organic_per_acre": 1000, "organic_unit": "ml"},
    ),
    "Apple___Cedar_apple_rust": _disease_entry(
        crop="Apple",
        disease_label="Cedar Apple Rust",
        pathogen="Gymnosporangium juniperi-virginianae",
        pathogen_type="Fungal",
        severity="Moderate",
        timeline="10–14 days to halt new lesion emergence",
        symptoms="Bright yellow-orange spots on upper leaf surfaces, often with tiny black specks in the center; underneath, raised cup-like spore tubes (aecia) form later in season.",
        differential="Unmistakable bright orange-gold pustules on upper leaves distinguish it from dark olive Apple Scab and purple-rimmed Frogeye leaf spot.",
        isolation="Remove nearby wild Eastern red cedar / juniper galls if feasible; pinch early isolated rust leaves on young saplings.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Systemic Triazole:</b> Apply <b>Myclobutanil 10% WP (0.5 g/L)</b> or <b>Propiconazole 25% EC (1 ml/L)</b> starting at pink-bud through petal-fall.\n"
            "• <b>Protectant Backup:</b> Apply <b>Mancozeb 75% WP (2 g/L)</b> every <b>7–10 days</b> during warm spring rains."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Sulfur Protectant:</b> Spray <b>Liquid/Wettable Sulfur (3 g/L)</b> preventively before orange spore release from cedar galls.\n"
            "• <b>Copper Soap:</b> Use <b>Copper Octanoate</b> at early bud break if sulfur-sensitive varieties are grown."
        ),
        preventative_detail=(
            "<b>Preventative & Host Management:</b>\n"
            "• <b>Alternate Host Control:</b> Clear wild juniper/cedar hosts within 300–500 meters when practical.\n"
            "• <b>Resistant Cultivars:</b> Plant rust-resistant varieties (e.g., Liberty, Freedom, Redfree)."
        ),
        summary_advice="Apply Myclobutanil or Mancozeb at 7–10 day intervals during spring spore release and prune nearby juniper galls.",
        spray_formula={"chemical_name": "Myclobutanil / Mancozeb 75% WP", "chemical_per_acre": 400, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Wettable Sulfur 80% WP", "organic_per_acre": 600, "organic_unit": "g"},
    ),
    "Cherry_(including_sour)___Powdery_mildew": _disease_entry(
        crop="Cherry",
        disease_label="Powdery Mildew",
        pathogen="Podosphaera clandestina",
        pathogen_type="Fungal",
        severity="Moderate",
        timeline="7–10 days to clear active white mycelial patches",
        symptoms="White to grayish powdery fungal patches coating young leaves, shoot tips, and fruit; infected leaves curl upward, become brittle, and stunt terminal shoots.",
        differential="Superficial white talcum-like powder on upper/lower leaves that wipes off partially—unlike Downy Mildew (restricted to underside with yellow upper oil spots).",
        isolation="Prune severely mildewed water sprouts and sucker growth from the tree base and dense upper crown.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Systemic Control:</b> Apply <b>Myclobutanil 10% WP (0.5 g/L)</b> or <b>Trifloxystrobin + Tebuconazole (0.5 g/L)</b>.\n"
            "• <b>Contact Control:</b> Spray <b>Wettable Sulfur 80% WP (2.5 g/L)</b> during cool morning hours (avoid spraying when temp >30°C)."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Contact Bio-Spray:</b> Apply <b>Potassium Bicarbonate (5 g/L)</b> or <b>Neem Oil (5 ml/L)</b> with mild surfactant.\n"
            "• <b>Biocontrol:</b> Spray <b>Bacillus subtilis (5 ml/L)</b> every 7 days on new tender flush."
        ),
        preventative_detail=(
            "<b>Preventative & Orchard Hygiene:</b>\n"
            "• <b>Water & Nutrition:</b> Avoid excessive nitrogen surges that stimulate susceptible succulent shoots; switch to drip irrigation.\n"
            "• <b>Airflow:</b> Prune to avoid shaded, stagnant humidity pockets."
        ),
        summary_advice="Spray Wettable Sulfur or Potassium Bicarbonate early morning, prune succulent suckers, and reduce excess nitrogen.",
        spray_formula={"chemical_name": "Wettable Sulfur 80% WP", "chemical_per_acre": 500, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Potassium Bicarbonate + Neem Oil", "organic_per_acre": 1000, "organic_unit": "g"},
    ),
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": _disease_entry(
        crop="Corn (Maize)",
        disease_label="Gray Leaf Spot",
        pathogen="Cercospora zeae-maydis",
        pathogen_type="Fungal",
        severity="High",
        timeline="10–14 days to protect upper ear leaves",
        symptoms="Narrow, rectangular tan-to-gray lesions strictly bounded by parallel leaf veins (matchstick appearance), starting on lower leaves and coalescing under prolonged humidity.",
        differential="Rectangular vein-bounded edges differentiate Gray Leaf Spot from Northern Corn Leaf Blight (long cigar-shaped lesions) and Common Rust (raised reddish-brown pustules).",
        isolation="Remove severely blighted lower leaves near field borders in small plots and avoid moving wet equipment across fields.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Strobilurin + Triazole Mix:</b> Apply <b>Azoxystrobin + Propiconazole (1 ml/L)</b> or <b>Pyraclostrobin (1 ml/L)</b> at tasseling (VT) to silking (R1).\n"
            "• <b>Triazole Alternative:</b> Spray <b>Propiconazole 25% EC (1 ml/L)</b> every <b>14 days</b> if ear-leaf canopy is threatened."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Biocontrol:</b> Apply <b>Pseudomonas fluorescens (10 ml/L)</b> or <b>Trichoderma viride (5 g/L)</b> preventively.\n"
            "• <b>Botanical Aid:</b> <b>Neem Oil (5 ml/L)</b> helps limit secondary spore spread in organic plots."
        ),
        preventative_detail=(
            "<b>Preventative & Field Management:</b>\n"
            "• <b>Crop Rotation & Tillage:</b> Rotate corn with soybean/legumes for 1–2 years and incorporate infected surface residue.\n"
            "• <b>Hybrids:</b> Select Gray Leaf Spot tolerant hybrids in continuous-corn zones."
        ),
        summary_advice="Protect ear leaves at VT–R1 stage with Azoxystrobin + Propiconazole and rotate away from continuous corn.",
        spray_formula={"chemical_name": "Azoxystrobin + Propiconazole", "chemical_per_acre": 200, "chemical_unit": "ml", "water_liters_per_acre": 200, "organic_name": "Pseudomonas fluorescens", "organic_per_acre": 2000, "organic_unit": "ml"},
    ),
    "Corn_(maize)___Common_rust_": _disease_entry(
        crop="Corn (Maize)",
        disease_label="Common Rust",
        pathogen="Puccinia sorghi",
        pathogen_type="Fungal",
        severity="Moderate",
        timeline="7–10 days after pustule suppression",
        symptoms="Small cinnamon-brown to brick-red powdery pustules scattered across both upper and lower leaf surfaces; pustules rupture the epidermis and darken as the plant matures.",
        differential="Raised powdery rust pustules on BOTH leaf sides (leaving rusty dust on fingers) separate Common Rust from flat rectangular Gray Leaf Spot or cigar-shaped Northern Blight.",
        isolation="In small gardens, remove heavily rusted lower leaves; monitor whorl leaves in cool (16–23°C), dewy weather.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Triazole Fungicide:</b> Spray <b>Propiconazole 25% EC (1 ml/L)</b> or <b>Tebuconazole 25.9% EC (1 ml/L)</b> at first sign of active pustules.\n"
            "• <b>Broad-Spectrum Option:</b> Apply <b>Azoxystrobin + Propiconazole (1 ml/L)</b> or <b>Mancozeb 75% WP (2 g/L)</b>."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Bio-Control Spray:</b> Apply <b>Trichoderma viride (10 g/L)</b> or <b>Bacillus amyloliquefaciens</b> preventively.\n"
            "• <b>Sulfur / Neem:</b> <b>Wettable Sulfur (2 g/L)</b> can suppress early pustule germination."
        ),
        preventative_detail=(
            "<b>Preventative & Cultural Care:</b>\n"
            "• <b>Hybrids & Planting Window:</b> Plant rust-resistant hybrids early to avoid peak windborne spore arrival.\n"
            "• <b>Nutrition:</b> Ensure balanced <b>Potassium</b> to strengthen leaf cuticle resistance."
        ),
        summary_advice="Apply Propiconazole or Tebuconazole (1 ml/L) if pustules spread toward the upper ear leaves.",
        spray_formula={"chemical_name": "Propiconazole 25% EC", "chemical_per_acre": 200, "chemical_unit": "ml", "water_liters_per_acre": 200, "organic_name": "Trichoderma viride 10g/L", "organic_per_acre": 2000, "organic_unit": "g"},
    ),
    "Corn_(maize)___Northern_Leaf_Blight": _disease_entry(
        crop="Corn (Maize)",
        disease_label="Northern Corn Leaf Blight",
        pathogen="Exserohilum turcicum",
        pathogen_type="Fungal",
        severity="High",
        timeline="10–14 days to arrest lesion elongation",
        symptoms="Long, elliptical 'cigar-shaped' grayish-green to tan lesions (5–15 cm long) along leaf blades, developing dark dusty fungal spores during damp conditions.",
        differential="Large canoe/cigar-shaped lesions crossing leaf veins clearly separate Northern Leaf Blight from narrow vein-restricted Gray Leaf Spot.",
        isolation="Avoid walking/machinery traffic through wet corn canopies; remove heavily blighted volunteer corn nearby.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Protectant + Systemic:</b> Apply <b>Mancozeb 75% WP (2 g/L)</b> or <b>Propiconazole 25% EC (1 ml/L)</b> at early lesion spread.\n"
            "• <b>Critical Stage Spray:</b> Use <b>Azoxystrobin + Propiconazole (1 ml/L)</b> between VT (tasseling) and R1 (silking) to protect grain fill."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Bio-Control:</b> Foliar spray of <b>Trichoderma harzianum (5 g/L)</b> or <b>Bacillus subtilis (5 ml/L)</b> at early onset.\n"
            "• <b>Compost Tea / Neem:</b> Supplement with <b>Neem Oil (5 ml/L)</b> to slow spore dispersal."
        ),
        preventative_detail=(
            "<b>Preventative & Cultural Care:</b>\n"
            "• <b>Resistant Hybrids:</b> Choose hybrids carrying Ht resistance genes.\n"
            "• <b>Residue & Rotation:</b> Bury infected corn stalks after harvest and rotate with non-cereal crops."
        ),
        summary_advice="Spray Mancozeb (2 g/L) or Propiconazole (1 ml/L) before lesions reach the ear leaf, and rotate crop residue.",
        spray_formula={"chemical_name": "Mancozeb 75% WP / Propiconazole", "chemical_per_acre": 400, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Trichoderma harzianum", "organic_per_acre": 1000, "organic_unit": "g"},
    ),
    "Grape___Black_rot": _disease_entry(
        crop="Grape",
        disease_label="Black Rot",
        pathogen="Guignardia bidwellii",
        pathogen_type="Fungal",
        severity="Critical",
        timeline="10–14 days with strict wet-weather protectant rotation",
        symptoms="Reddish-brown circular leaf spots with dark margins and tiny black pinhead fruiting bodies (pycnidia) arranged in a ring inside the lesion; berries shrivel into hard black mummies.",
        differential="Tiny black dot-like pycnidia inside tan spots separate Black Rot from Esca ('tiger-stripe' interveinal scorching) and Downy Mildew (white downy underside patches).",
        isolation="Immediately remove and burn all mummified berry clusters, infected tendrils, and heavily spotted leaves from the trellis.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Pre-Bloom / Post-Bloom:</b> Apply <b>Mancozeb 75% WP (2 g/L)</b> or <b>Captan 50% WP (2 g/L)</b> before rain.\n"
            "• <b>Curative / Systemic:</b> Apply <b>Myclobutanil 10% WP (0.5–1 g/L)</b> or <b>Tebuconazole 25.9% EC (1 ml/L)</b> every <b>7–10 days</b> in humid weather."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Copper / Bordeaux:</b> Apply <b>Copper Oxychloride (2.5 g/L)</b> or <b>Bordeaux mixture (3 g/L)</b> early in the season.\n"
            "• <b>Biocontrol:</b> Spray <b>Bacillus subtilis (5 ml/L)</b> preventively to outcompete germinating spores."
        ),
        preventative_detail=(
            "<b>Preventative & Canopy Management:</b>\n"
            "• <b>Winter Pruning:</b> Remove every mummified cluster and infected cane during dormancy.\n"
            "• <b>Trellis Airflow:</b> Leaf-pull around fruiting zones and use drip irrigation exclusively."
        ),
        summary_advice="Remove all mummified berries and apply Mancozeb or Myclobutanil every 7–10 days during wet weather.",
        spray_formula={"chemical_name": "Mancozeb 75% WP", "chemical_per_acre": 400, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Bacillus subtilis / Bordeaux", "organic_per_acre": 1000, "organic_unit": "ml"},
    ),
    "Grape___Esca_(Black_Measles)": _disease_entry(
        crop="Grape",
        disease_label="Esca (Black Measles)",
        pathogen="Phaeomoniella chlamydospora & Phaeoacremonium spp.",
        pathogen_type="Fungal (Trunk Complex)",
        severity="Critical",
        timeline="Long-term trunk management — foliar symptoms stabilize over 2–4 weeks",
        symptoms="Characteristic 'tiger-stripe' interveinal chlorosis and reddish-brown scorching between green leaf veins; berries show dark 'measles' speckles.",
        differential="Interveinal tiger-stripe banding without discrete round pycnidia spots separates Esca from Black Rot and Isariopsis Leaf Blight.",
        isolation="Tag affected vines; avoid pruning Esca vines right before rain and remove dead/cankered woody cordons back to healthy white wood.",
        chemical_detail=(
            "<b>Targeted Trunk & Wound Protocol:</b>\n"
            "• <b>Note:</b> Foliar fungicides cannot cure internal wood colonization; focus on <b>pruning wound protection</b>.\n"
            "• <b>Wound Sealant / Paste:</b> Paint fresh pruning cuts immediately with <b>Thiophanate-methyl</b> paste or <b>Boric acid / Copper oxychloride</b> sealant.\n"
            "• <b>Secondary Foliar Support:</b> Use <b>Fosetyl-Al (2 g/L)</b> or potassium phosphite to reduce foliar stress."
        ),
        biological_detail=(
            "<b>Biological Trunk Protection:</b>\n"
            "• <b>Trichoderma Wound Barrier:</b> Apply <b>Trichoderma atroviride / T. harzianum (10 g/L)</b> directly onto fresh pruning cuts within 24 hours of winter pruning.\n"
            "• <b>Tool Sanitation:</b> Dip secateurs in 70% ethanol or 10% sodium hypochlorite between every vine."
        ),
        preventative_detail=(
            "<b>Preventative & Vineyard Renewal:</b>\n"
            "• <b>Dry-Weather Pruning:</b> Double-prune late in dry weather when sap bleed seals wounds quickly.\n"
            "• <b>Trunk Renewal:</b> Train a healthy basal sucker to replace severely affected old trunks."
        ),
        summary_advice="Sanitize pruning tools, protect fresh cuts with Trichoderma or Thiophanate-methyl paste, and schedule trunk renewal.",
        spray_formula={"chemical_name": "Fosetyl-Al + Wound Paste", "chemical_per_acre": 400, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Trichoderma Wound Bio-Barrier", "organic_per_acre": 1000, "organic_unit": "g"},
    ),
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": _disease_entry(
        crop="Grape",
        disease_label="Leaf Blight (Isariopsis Leaf Spot)",
        pathogen="Pseudocercospora vitis",
        pathogen_type="Fungal",
        severity="Moderate",
        timeline="10–14 days to prevent premature defoliation",
        symptoms="Irregular dark brown to reddish-purple blotches scattered across mature leaves, turning necrotic and dark on the underside with premature leaf fall.",
        differential="Irregular angular brown blotches without black pycnidia dots or interveinal tiger stripes distinguish it from Black Rot and Esca.",
        isolation="Gather and destroy fallen blighted leaves beneath the trellis to break spore carry-over.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Fungicide Spray:</b> Apply <b>Mancozeb 75% WP (2 g/L)</b> or <b>Copper Oxychloride 50% WP (2.5 g/L)</b>.\n"
            "• <b>Systemic Rotation:</b> Use <b>Carbendazim + Mancozeb (2 g/L)</b> or <b>Azoxystrobin (1 ml/L)</b> every <b>10–14 days</b>."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Bio-Control:</b> Foliar spray of <b>Pseudomonas fluorescens (5–10 ml/L)</b> or <b>Bacillus subtilis (5 ml/L)</b>.\n"
            "• <b>Organic Copper:</b> 1% <b>Bordeaux mixture</b> or <b>Neem Oil (5 ml/L)</b>."
        ),
        preventative_detail=(
            "<b>Preventative & Vineyard Hygiene:</b>\n"
            "• <b>Vineyard Cleanup:</b> Plow under or remove fallen leaves after harvest.\n"
            "• <b>Nutrition & Canopy:</b> Keep vines balanced in potassium and avoid dense shaded foliage."
        ),
        summary_advice="Apply Mancozeb or Copper Oxychloride (2–2.5 g/L) and clear fallen infected grape leaves.",
        spray_formula={"chemical_name": "Copper Oxychloride / Mancozeb", "chemical_per_acre": 500, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Pseudomonas fluorescens", "organic_per_acre": 1500, "organic_unit": "ml"},
    ),
    "Orange___Haunglongbing_(Citrus_greening)": _disease_entry(
        crop="Orange / Citrus",
        disease_label="Huanglongbing (Citrus Greening)",
        pathogen="Candidatus Liberibacter asiaticus",
        pathogen_type="Bacterial (Phloem-Limited, Vector-Borne)",
        severity="Critical",
        timeline="Systemic bacterial disease — focus on immediate vector suppression & tree management",
        symptoms="Asymmetrical yellow 'blotchy mottle' across leaf midribs (different from symmetric zinc/iron deficiency), thickened corky veins, twig dieback, and lopsided bitter green fruit.",
        differential="Crucial check: nutrient deficiencies (Zinc/Manganese) create <b>symmetrical</b> yellowing across both halves of the leaf blade, whereas HLB blotchy mottle is <b>asymmetrical</b> across the midrib.",
        isolation="Do NOT propagate budwood from this tree. Immediately inspect new flush shoots for Asian citrus psyllids (ACP) and isolate/remove severely declining trees.",
        chemical_detail=(
            "<b>Vector Control & Nutritional Therapy (No Fungicide Works):</b>\n"
            "• <b>Important:</b> Fungicides will NOT cure HLB. Target the <b>Asian Citrus Psyllid</b> vector with <b>Imidacloprid (0.4 ml/L)</b> or <b>Thiamethoxam (0.25 g/L)</b> on new flush.\n"
            "• <b>Foliar Nutrition Support:</b> Apply chelated <b>Zinc + Manganese + Boron</b> micronutrient spray to ease phloem stress in mild trees."
        ),
        biological_detail=(
            "<b>Organic Vector & Root Support:</b>\n"
            "• <b>Horticultural / Neem Oil:</b> Spray <b>1% Horticultural Mineral Oil</b> or <b>Neem Oil (5 ml/L)</b> on young flushes to smother psyllid nymphs.\n"
            "• <b>Beneficial Insects:</b> Conserve <i>Tamarixia radiata</i> parasitic wasps and ladybeetles."
        ),
        preventative_detail=(
            "<b>Preventative Quarantine Protocol:</b>\n"
            "• <b>Certified Nursery Stock:</b> Only plant HLB-free, screenhouse-grown citrus saplings.\n"
            "• <b>KVK / Extension Confirmation:</b> Confirm with PCR testing via local agricultural extension before orchard-wide removal."
        ),
        summary_advice="Verify asymmetric blotchy mottle, control Asian citrus psyllids immediately, and consult local agronomy extension for HLB management.",
        spray_formula={"chemical_name": "Imidacloprid (Psyllid Vector Control)", "chemical_per_acre": 80, "chemical_unit": "ml", "water_liters_per_acre": 200, "organic_name": "Neem Oil / Horticultural Oil", "organic_per_acre": 1000, "organic_unit": "ml"},
    ),
    "Peach___Bacterial_spot": _disease_entry(
        crop="Peach",
        disease_label="Bacterial Spot",
        pathogen="Xanthomonas arboricola pv. pruni",
        pathogen_type="Bacterial",
        severity="High",
        timeline="10–14 days to protect developing leaves and fruit",
        symptoms="Small angular water-soaked spots bounded by veins that turn reddish-purple/black and drop out, creating ragged 'shot-hole' perforations and yellowing premature leaf drop.",
        differential="Angular vein-bounded lesions that fall out into shot-holes plus sunken fruit pits distinguish Bacterial Spot from fungal Peach Leaf Curl (puckered distorted leaves).",
        isolation="Avoid overhead sprinklers; prune damaged wind-whipped outer shoots after dry weather settles.",
        chemical_detail=(
            "<b>Recommended Bactericide Control Plan:</b>\n"
            "• <b>Copper Bactericide:</b> Apply low-rate <b>Copper Hydroxide (1.5–2 g/L)</b> or <b>Copper Oxychloride (2.5 g/L)</b> (note: excessive copper on active peach foliage can cause phytotoxicity).\n"
            "• <b>Antibiotic / Rotation (where permitted):</b> Alternate with <b>Oxytetracycline</b> per local label during high-risk warm rains."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Bio-Bactericide:</b> Spray <b>Bacillus subtilis (Serenade, 5 ml/L)</b> or <b>Pseudomonas fluorescens (10 ml/L)</b> every 7 days.\n"
            "• <b>Dormant Spray:</b> Apply higher-rate copper at leaf-fall and bud-swell before green tissue emerges."
        ),
        preventative_detail=(
            "<b>Preventative & Orchard Management:</b>\n"
            "• <b>Windbreaks & Drip Irrigation:</b> Reduce wind-blown sand abrasion (entry wounds for bacteria) and keep canopy dry.\n"
            "• <b>Balanced Nitrogen:</b> Avoid excessive succulent growth."
        ),
        summary_advice="Apply low-rate Copper Hydroxide or Bacillus subtilis bactericide, stop overhead watering, and protect against wind injury.",
        spray_formula={"chemical_name": "Copper Hydroxide (Low-Rate)", "chemical_per_acre": 350, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Bacillus subtilis / Pseudomonas", "organic_per_acre": 1000, "organic_unit": "ml"},
    ),
    "Pepper,_bell___Bacterial_spot": _disease_entry(
        crop="Bell Pepper",
        disease_label="Bacterial Spot",
        pathogen="Xanthomonas campestris pv. vesicatoria",
        pathogen_type="Bacterial",
        severity="High",
        timeline="7–14 days to halt leaf drop and fruit scabs",
        symptoms="Small water-soaked greasy spots on leaf undersides that enlarge into dark brown/black lesions with yellow halos; severe spotting turns leaves yellow and drops them.",
        differential="Greasy water-soaked look on undersides and absence of concentric target rings separate Bacterial Spot from Cercospora Frogeye spot or Alternaria blight.",
        isolation="Immediately remove severely spotted lower leaves and NEVER handle or harvest wet pepper plants (bacteria spread on hands/tools).",
        chemical_detail=(
            "<b>Recommended Bactericide Control Plan:</b>\n"
            "• <b>Copper + Mancozeb Tank Mix:</b> Spray <b>Copper Hydroxide (2 g/L) + Mancozeb 75% WP (2 g/L)</b> every <b>7–10 days</b> (combining Mancozeb boosts efficacy against copper-tolerant strains).\n"
            "• <b>Alternative Copper:</b> <b>Copper Oxychloride 50% WP (2.5–3 g/L)</b>."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Bio-Bactericide:</b> Foliar spray of <b>Bacillus subtilis (5 ml/L)</b> or <b>Pseudomonas fluorescens (10 ml/L)</b> weekly.\n"
            "• <b>Root Shield:</b> Drench root zone with <b>Trichoderma harzianum (10 g/L)</b> to strengthen plant immunity."
        ),
        preventative_detail=(
            "<b>Preventative & Field Hygiene:</b>\n"
            "• <b>Clean Seedlings & Drip:</b> Use certified disease-free transplants and switch strictly to drip irrigation + plastic mulch.\n"
            "• <b>Rotation:</b> Rotate away from peppers and tomatoes for 2–3 years."
        ),
        summary_advice="Spray Copper Hydroxide + Mancozeb mix every 7–10 days, work only in dry foliage, and switch to drip irrigation.",
        spray_formula={"chemical_name": "Copper Hydroxide + Mancozeb", "chemical_per_acre": 500, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Bacillus subtilis Bio-Spray", "organic_per_acre": 1000, "organic_unit": "ml"},
    ),
    "Potato___Early_blight": _disease_entry(
        crop="Potato",
        disease_label="Early Blight",
        pathogen="Alternaria solani",
        pathogen_type="Fungal",
        severity="High",
        timeline="10–14 days to stop upward defoliation",
        symptoms="Dark brown to black lesions with distinct concentric 'target-board' rings surrounded by yellow chlorotic halos, appearing first on older lower leaves.",
        differential="Dry leathery concentric target-rings separate Early Blight from Late Blight (which shows rapidly spreading wet black patches with white mold underneath).",
        isolation="Prune and bury/burn heavily yellowing lower leaves and remove solanaceous weeds (nightshade/volunteer potato).",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Protectant Spray:</b> Apply <b>Mancozeb 75% WP (2 g/L)</b> or <b>Chlorothalonil 75% WP (2 g/L)</b> every <b>7–10 days</b>.\n"
            "• <b>Systemic Control:</b> Rotate with <b>Azoxystrobin + Difenoconazole (0.75 ml/L)</b> or <b>Tebuconazole 25.9% EC (1 ml/L)</b> when spots multiply."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Biocontrol:</b> Spray <b>Trichoderma viride (10 g/L)</b> or <b>Pseudomonas fluorescens (10 ml/L)</b> every 10–14 days.\n"
            "• <b>Neem Oil:</b> Mix <b>Neem Oil (5 ml/L)</b> with mild liquid soap emulsifier to slow spore germination."
        ),
        preventative_detail=(
            "<b>Preventative & Nutrient Management:</b>\n"
            "• <b>Adequate Fertility:</b> Early Blight thrives on Nitrogen-starved/stressed plants—maintain balanced NPK and calcium.\n"
            "• <b>Irrigation & Rotation:</b> Use drip/furrow irrigation (never evening sprinklers) and rotate 2–3 years."
        ),
        summary_advice="Apply Mancozeb or Azoxystrobin + Difenoconazole, clear lower infected foliage, and avoid plant nutrient stress.",
        spray_formula={"chemical_name": "Mancozeb 75% WP", "chemical_per_acre": 400, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Trichoderma viride + Neem Oil", "organic_per_acre": 1000, "organic_unit": "ml"},
    ),
    "Potato___Late_blight": _disease_entry(
        crop="Potato",
        disease_label="Late Blight",
        pathogen="Phytophthora infestans",
        pathogen_type="Oomycete (Water Mold)",
        severity="Critical",
        timeline="Urgent — intervene within 24–48 hours; reassess in 5–7 days",
        symptoms="Pale green to purplish-black water-soaked irregular blotches expanding rapidly across leaves and stems, with white cottony mold growth on leaf undersides during cool humid mornings.",
        differential="Rapidly spreading wet greasy blotches with white underside mildew (and musty odor) distinguish Late Blight from dry concentric-ring Early Blight.",
        isolation="URGENT: Pull and bag isolated hotspot plants immediately; destroy cull piles and volunteer potatoes so spores do not destroy the entire field within days.",
        chemical_detail=(
            "<b>Urgent Oomycete Control Plan (Do Not Delay):</b>\n"
            "• <b>Curative Systemic Spray:</b> Immediately apply <b>Metalaxyl-M 4% + Mancozeb 64% WP (Ridomil Gold, 2.5 g/L)</b> or <b>Cymoxanil + Mancozeb (2.5 g/L)</b>.\n"
            "• <b>Protectant Follow-Up:</b> Re-spray every <b>5–7 days</b> in wet/foggy weather using <b>Copper Oxychloride (3 g/L)</b> or <b>Mandipropamid</b>."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Copper Protectant:</b> Spray <b>Bordeaux mixture (3 g/L)</b> or <b>Copper Hydroxide (2.5 g/L)</b> thoroughly covering leaf undersides.\n"
            "• <b>Biocontrol Aid:</b> <b>Bacillus subtilis (5 g/L)</b> and <b>Trichoderma viride</b> soil drench suppress secondary tuber rot."
        ),
        preventative_detail=(
            "<b>Preventative & Harvest Protection:</b>\n"
            "• <b>Hilling & Vine Kill:</b> Keep tubers well-hilled with soil and kill vines 14 days before harvest if blight occurs to prevent tuber rot.\n"
            "• <b>Seed Quality:</b> Plant certified blight-free tubers and blight-tolerant varieties."
        ),
        summary_advice="URGENT: Spray Metalaxyl-M + Mancozeb (2.5 g/L) immediately, eliminate hotspot foliage, and hill soil over tubers.",
        spray_formula={"chemical_name": "Metalaxyl-M + Mancozeb (Ridomil Gold)", "chemical_per_acre": 500, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Copper Hydroxide / Bordeaux", "organic_per_acre": 600, "organic_unit": "g"},
    ),
    "Squash___Powdery_mildew": _disease_entry(
        crop="Squash / Cucurbit",
        disease_label="Powdery Mildew",
        pathogen="Podosphaera xanthii",
        pathogen_type="Fungal",
        severity="Moderate",
        timeline="7–10 days to preserve photosynthetic canopy",
        symptoms="Circular white talcum-like powdery spots on upper and lower surfaces of older shaded leaves and petioles; leaves eventually turn yellow, brittle, and dry brown.",
        differential="Dusty white fungal coating on BOTH upper and lower surfaces separates Powdery Mildew from Downy Mildew (angular yellow upper blocks with purple-gray underside fuzz).",
        isolation="Clip off the oldest heavily coated basal leaves near the crown and dispose away from the garden.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Contact Control:</b> Spray <b>Wettable Sulfur 80% WP (2.5 g/L)</b> or <b>Chlorothalonil 75% WP (2 g/L)</b> covering both leaf faces (avoid sulfur above 32°C).\n"
            "• <b>Systemic Rotation:</b> Apply <b>Azoxystrobin (1 ml/L)</b> or <b>Myclobutanil (0.5 g/L)</b> every <b>7–10 days</b>."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Organic Contact Spray:</b> Mix <b>Potassium Bicarbonate (5 g/L)</b> or <b>Neem Oil (5 ml/L)</b> + mild liquid soap every 7 days.\n"
            "• <b>Biocontrol:</b> Spray <b>Bacillus subtilis (5 ml/L)</b> preventively on young leaves."
        ),
        preventative_detail=(
            "<b>Preventative & Cultural Care:</b>\n"
            "• <b>Airflow & Sunlight:</b> Space vines generously, control weeds, and water at the soil base in morning hours.\n"
            "• <b>Resistant Seeds:</b> Choose PM-resistant squash/pumpkin hybrids."
        ),
        summary_advice="Prune heavily mildewed older leaves and spray Potassium Bicarbonate, Neem Oil, or Sulfur covering both leaf surfaces.",
        spray_formula={"chemical_name": "Wettable Sulfur 80% WP / Azoxystrobin", "chemical_per_acre": 500, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Potassium Bicarbonate + Neem Oil", "organic_per_acre": 1000, "organic_unit": "g"},
    ),
    "Strawberry___Leaf_scorch": _disease_entry(
        crop="Strawberry",
        disease_label="Leaf Scorch",
        pathogen="Diplocarpon earlianum",
        pathogen_type="Fungal",
        severity="Moderate",
        timeline="10–14 days for new runner leaves to emerge clean",
        symptoms="Numerous small irregular dark purple-to-red blotches on upper leaf surfaces; lesions coalesce turning the leaf tissue brown and dry, giving a scorched burned appearance.",
        differential="Irregular solid purple blotches WITHOUT white centers separate Leaf Scorch from Common Leaf Spot (purple spots with distinct white/gray centers).",
        isolation="Remove old scorched outer leaves and avoid overhead misting during warm humid afternoons.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Protectant Fungicide:</b> Apply <b>Captan 50% WP (2.5–3 g/L)</b> or <b>Mancozeb (2 g/L)</b> every <b>10–14 days</b> (observe pre-harvest interval).\n"
            "• <b>Systemic Control:</b> Rotate with <b>Myclobutanil 10% WP (0.5 g/L)</b> or <b>Azoxystrobin (1 ml/L)</b>."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Biocontrol:</b> Spray <b>Bacillus subtilis (5 ml/L)</b> every 7 days.\n"
            "• <b>Neem & Copper:</b> Apply <b>Neem Oil (5 ml/L)</b> or low-rate <b>Copper Octanoate</b> post-harvest."
        ),
        preventative_detail=(
            "<b>Preventative & Cultural Care:</b>\n"
            "• <b>Renovation & Mulch:</b> Mow/remove old infected foliage after harvest and use straw/plastic mulch to block soil splash.\n"
            "• <b>Drip Irrigation:</b> Keep berries and crowns dry."
        ),
        summary_advice="Trim scorched outer leaves, switch to drip irrigation + mulch, and spray Captan or Bacillus subtilis.",
        spray_formula={"chemical_name": "Captan 50% WP", "chemical_per_acre": 500, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Bacillus subtilis / Neem Oil", "organic_per_acre": 1000, "organic_unit": "ml"},
    ),
    "Tomato___Bacterial_spot": _disease_entry(
        crop="Tomato",
        disease_label="Bacterial Spot",
        pathogen="Xanthomonas perforans / X. vesicatoria",
        pathogen_type="Bacterial",
        severity="High",
        timeline="7–14 days to stabilize foliage",
        symptoms="Small dark brown-to-black water-soaked circular spots (<3 mm) with narrow yellow halos on leaves, stems, and sepals; centers may crack or drop out as spots coalesce.",
        differential="Small dark greasy/water-soaked spots without concentric target rings separate Bacterial Spot from Early Blight (large target rings) and Septoria (tiny gray centers with black specks).",
        isolation="Prune heavily spotted bottom leaves during dry midday weather and disinfect pruning shears between plants.",
        chemical_detail=(
            "<b>Recommended Bactericide Control Plan:</b>\n"
            "• <b>Copper + Mancozeb Synergy:</b> Apply <b>Copper Hydroxide (2 g/L) + Mancozeb 75% WP (2 g/L)</b> every <b>7–10 days</b>.\n"
            "• <b>Protectant Copper:</b> <b>Copper Oxychloride 50% WP (2.5–3 g/L)</b>."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Bio-Bactericide:</b> Apply <b>Bacillus subtilis (Serenade, 5 ml/L)</b> or <b>Pseudomonas fluorescens (10 ml/L)</b> weekly.\n"
            "• <b>Plant Immunity:</b> Apply potassium silicate or <b>Trichoderma</b> root drench."
        ),
        preventative_detail=(
            "<b>Preventative & Field Hygiene:</b>\n"
            "• <b>Zero Wet Handling:</b> Never prune, tie, or harvest when leaves are wet with dew or rain.\n"
            "• <b>Mulch & Drip:</b> Use straw/plastic mulch and drip irrigation; rotate 2–3 years away from solanaceae."
        ),
        summary_advice="Spray Copper Hydroxide + Mancozeb (2 g/L each) every 7–10 days, avoid handling wet plants, and stake + mulch.",
        spray_formula={"chemical_name": "Copper Hydroxide + Mancozeb", "chemical_per_acre": 500, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Bacillus subtilis Bio-Spray", "organic_per_acre": 1000, "organic_unit": "ml"},
    ),
    "Tomato___Early_blight": _disease_entry(
        crop="Tomato",
        disease_label="Early Blight",
        pathogen="Alternaria solani",
        pathogen_type="Fungal",
        severity="High",
        timeline="10–14 days to arrest defoliation",
        symptoms="Dark brown circular spots showing concentric 'bullseye / target-board' rings surrounded by bright yellow halos on older lower leaves; severe cases cause stem collar rot and sunscald on fruit.",
        differential="Concentric bullseye rings on older lower leaves distinguish Early Blight from Septoria Leaf Spot (tiny gray-centered pinhead spots) and Late Blight (wet spreading patches).",
        isolation="Prune off all infected bottom leaves up to 30 cm above soil line and mulch soil to stop rain-splash spores.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Protectant Fungicide:</b> Spray <b>Mancozeb 75% WP (2 g/L)</b> or <b>Chlorothalonil 75% WP (2 g/L)</b> every <b>7–10 days</b>.\n"
            "• <b>Systemic Control:</b> Rotate with <b>Tebuconazole 25.9% EC (1 ml/L)</b> or <b>Azoxystrobin + Difenoconazole (0.75 ml/L)</b>."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Neem & Biocontrol:</b> Apply <b>Neem Oil (5 ml/L)</b> + emulsifier every 7 days, or foliar spray <b>Trichoderma harzianum (5 g/L)</b>.\n"
            "• <b>Bacterial Antagonist:</b> Spray <b>Bacillus subtilis (5 ml/L)</b>."
        ),
        preventative_detail=(
            "<b>Preventative & Cultural Care:</b>\n"
            "• <b>Stake & Mulch:</b> Support plants upright, remove bottom suckers, and apply drip irrigation.\n"
            "• <b>Rotation:</b> Rotate out of tomatoes/potatoes/peppers for 2–3 years."
        ),
        summary_advice="Prune lower target-spotted leaves, apply mulch, and spray Mancozeb or Chlorothalonil every 7–10 days.",
        spray_formula={"chemical_name": "Mancozeb 75% WP / Chlorothalonil", "chemical_per_acre": 400, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Trichoderma + Neem Oil", "organic_per_acre": 1000, "organic_unit": "ml"},
    ),
    "Tomato___Late_blight": _disease_entry(
        crop="Tomato",
        disease_label="Late Blight",
        pathogen="Phytophthora infestans",
        pathogen_type="Oomycete (Water Mold)",
        severity="Critical",
        timeline="Urgent — treat within 24–48 hours; monitor every 5 days",
        symptoms="Large, irregular water-soaked gray-green to dark brown blotches on leaves and stems, accompanied by delicate white cottony mold on leaf undersides in humid weather and firm greasy dark fruit rot.",
        differential="Fast-spreading wet blotches with white underside spore fuzz (and dark stem lesions) distinguish Late Blight from dry target-ring Early Blight.",
        isolation="URGENT: Bag and discard isolated severely blighted plants immediately—never compost Late Blight debris.",
        chemical_detail=(
            "<b>Urgent Oomycete Control Plan:</b>\n"
            "• <b>Curative Systemic Spray:</b> Immediately spray <b>Metalaxyl-M 4% + Mancozeb 64% WP (Ridomil Gold, 2.5 g/L)</b> or <b>Cymoxanil + Mancozeb (2.5 g/L)</b>.\n"
            "• <b>Protectant Rotation:</b> Follow every <b>5–7 days</b> during rain/fog with <b>Mancozeb (2 g/L)</b> or <b>Copper Oxychloride (3 g/L)</b>."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Copper Protectant:</b> Coat upper and lower leaf surfaces thoroughly with <b>Copper Hydroxide (2.5 g/L)</b>.\n"
            "• <b>Biocontrol:</b> Spray <b>Bacillus subtilis (5 g/L)</b> and drench roots with <b>Trichoderma viride (10 g/L)</b>."
        ),
        preventative_detail=(
            "<b>Preventative & Cultural Care:</b>\n"
            "• <b>Spacing & Airflow:</b> Space plants 60 cm apart, prune suckers, and use morning drip irrigation.\n"
            "• <b>Destroy Volunteers:</b> Clear nearby infected potato/tomato volunteers."
        ),
        summary_advice="URGENT: Spray Metalaxyl-M + Mancozeb (2.5 g/L) immediately, bag infected hotspots, and keep foliage dry.",
        spray_formula={"chemical_name": "Metalaxyl-M + Mancozeb (Ridomil Gold)", "chemical_per_acre": 500, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Copper Hydroxide / Bacillus", "organic_per_acre": 500, "organic_unit": "g"},
    ),
    "Tomato___Leaf_Mold": _disease_entry(
        crop="Tomato",
        disease_label="Leaf Mold",
        pathogen="Passalora fulva (syn. Fulvia fulva)",
        pathogen_type="Fungal",
        severity="Moderate",
        timeline="7–12 days with humidity reduction + fungicide spray",
        symptoms="Pale green to bright yellow irregular blotches on the upper leaf surface directly above olive-green to purplish-brown velvety mold cushions on the lower surface.",
        differential="Flip the leaf over! Olive-brown velvety mold confined strictly to the underside beneath yellow upper blotches confirms Leaf Mold (unlike white Late Blight fuzz).",
        isolation="Prune lower crowded leaves to open airflow and lower greenhouse/polyhouse relative humidity below 85%.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Protectant Fungicide:</b> Spray <b>Copper Oxychloride 50% WP (2.5 g/L)</b> or <b>Mancozeb 75% WP (2 g/L)</b> directing nozzles upward onto leaf undersides.\n"
            "• <b>Systemic Control:</b> Rotate with <b>Azoxystrobin (1 ml/L)</b> or <b>Difenoconazole (0.5 ml/L)</b> every <b>7–10 days</b>."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Biocontrol:</b> Apply <b>Trichoderma viride (5 g/L)</b> or <b>Pseudomonas fluorescens (10 ml/L)</b> onto undersides.\n"
            "• <b>Botanical Aid:</b> <b>Neem Oil (5 ml/L)</b> with soap emulsifier."
        ),
        preventative_detail=(
            "<b>Preventative & Greenhouse Climate Control:</b>\n"
            "• <b>Humidity Management:</b> Vent polyhouses early morning, use circulation fans, and keep RH <85%.\n"
            "• <b>Resistant Varieties:</b> Plant Cf-gene resistant tomato hybrids."
        ),
        summary_advice="Ventilate canopy to keep humidity below 85%, prune lower leaves, and spray leaf undersides with Copper Oxychloride or Azoxystrobin.",
        spray_formula={"chemical_name": "Copper Oxychloride 50% WP", "chemical_per_acre": 500, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Trichoderma viride / Neem", "organic_per_acre": 1000, "organic_unit": "g"},
    ),
    "Tomato___Septoria_leaf_spot": _disease_entry(
        crop="Tomato",
        disease_label="Septoria Leaf Spot",
        pathogen="Septoria lycopersici",
        pathogen_type="Fungal",
        severity="High",
        timeline="10–14 days to protect mid-and-upper canopy",
        symptoms="Clusters of small circular spots (2–3 mm) with dark brown borders and light tan/gray centers containing tiny black pinpoint pycnidia; infected lower leaves yellow and drop rapidly.",
        differential="Uniform small circular spots with pale gray centers and black pin-dots (use a hand lens) distinguish Septoria from large bullseye Early Blight and water-soaked Bacterial Spot.",
        isolation="Strip infected lower leaves carefully without brushing healthy upper leaves; apply fresh mulch over bare soil.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Protectant Fungicide:</b> Apply <b>Chlorothalonil 75% WP (2 g/L)</b> or <b>Mancozeb 75% WP (2 g/L)</b> every <b>7–10 days</b>.\n"
            "• <b>Copper / Systemic Option:</b> Rotate with <b>Copper Hydroxide (2 g/L)</b> or <b>Azoxystrobin (1 ml/L)</b>."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Organic Spray:</b> Apply <b>Copper Octanoate</b> or <b>Bacillus subtilis (5 ml/L)</b> weekly starting at lower-leaf onset.\n"
            "• <b>Neem Shield:</b> <b>Neem Oil (5 ml/L)</b> slows spore splash spread."
        ),
        preventative_detail=(
            "<b>Preventative & Field Hygiene:</b>\n"
            "• <b>Splash Barrier:</b> Mulch soil thoroughly and stake/cage tomatoes high off the ground.\n"
            "• <b>Weed Control:</b> Remove horsenettle and nightshade weeds that harbor Septoria."
        ),
        summary_advice="Strip affected lower leaves, mulch soil against splash, and spray Chlorothalonil or Mancozeb every 7–10 days.",
        spray_formula={"chemical_name": "Chlorothalonil / Mancozeb 75% WP", "chemical_per_acre": 400, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Bacillus subtilis / Copper Soap", "organic_per_acre": 1000, "organic_unit": "ml"},
    ),
    "Tomato___Spider_mites Two-spotted_spider_mite": _disease_entry(
        crop="Tomato",
        disease_label="Two-Spotted Spider Mite Infestation",
        pathogen="Tetranychus urticae",
        pathogen_type="Pest / Mite (Arachnid)",
        severity="High",
        timeline="5–10 days with two-cycle miticide/oil sprays (targeting eggs & adults)",
        symptoms="Fine yellow/white pinprick 'stippling' on upper leaf surfaces, bronze curling leaves, and delicate silky webbing on leaf undersides with tiny moving mites visible under a 10x lens.",
        differential="Check leaf undersides with white paper (tap leaf—tiny moving dots fall) and look for fine webbing + pinprick stippling; fungicides will NOT fix Spider Mites!",
        isolation="Clip heavily webbed shoots into a sealed bag; rinse dust off nearby plants (dusty hot weather triggers mite explosions).",
        chemical_detail=(
            "<b>Targeted Miticide / Acaricide Plan (Do NOT Use Fungicides):</b>\n"
            "• <b>Acaricide Spray:</b> Apply <b>Abamectin 1.9% EC (0.5–0.75 ml/L)</b> or <b>Spiromesifen 22.9% SC (0.8 ml/L)</b> targeting leaf undersides.\n"
            "• <b>Egg + Nymph Follow-Up:</b> Repeat after <b>5–7 days</b> (or alternate with <b>Hexythiazox / Wettable Sulfur 2 g/L</b>) to break the 5-day egg hatch cycle."
        ),
        biological_detail=(
            "<b>Organic & Biological Mite Control:</b>\n"
            "• <b>Horticultural / Neem Oil:</b> Spray <b>Insecticidal Soap + Neem Oil (5 ml/L)</b> thoroughly under leaves at dusk.\n"
            "• <b>Predatory Mites:</b> Release <i>Phytoseiulus persimilis</i> or <i>Amblyseius californicus</i> after oil residues dry (avoid broad-spectrum insecticides that kill predators!)."
        ),
        preventative_detail=(
            "<b>Preventative & Microclimate Care:</b>\n"
            "• <b>Avoid Drought & Dust:</b> Keep plants well-irrigated and reduce field dust.\n"
            "• <b>Skip Broad Insecticides:</b> Avoid pyrethroids/organophosphates that wipe out natural mite predators."
        ),
        summary_advice="Confirmed Arachnid Mite Pest (not a fungus). Spray Abamectin or Neem + Insecticidal Soap onto leaf undersides twice, 5–7 days apart.",
        spray_formula={"chemical_name": "Abamectin 1.9% EC (Miticide)", "chemical_per_acre": 150, "chemical_unit": "ml", "water_liters_per_acre": 200, "organic_name": "Neem Oil + Insecticidal Soap", "organic_per_acre": 1000, "organic_unit": "ml"},
    ),
    "Tomato___Target_Spot": _disease_entry(
        crop="Tomato",
        disease_label="Target Spot",
        pathogen="Corynespora cassiicola",
        pathogen_type="Fungal",
        severity="High",
        timeline="10–14 days to protect fruit and upper foliage",
        symptoms="Small pinpoint water-soaked spots enlarging to light-brown lesions with prominent concentric target rings and yellow halos, plus deep sunken crater spots on green/ripe tomatoes.",
        differential="Closely mimics Early Blight on leaves, but Target Spot produces pale-brown sunken fruit craters and thrives in warm humid (>25°C) greenhouses.",
        isolation="Remove badly spotted inner lower canopy leaves to eliminate humid pockets and improve spray penetration.",
        chemical_detail=(
            "<b>Recommended Chemical Control Plan:</b>\n"
            "• <b>Protectant + Systemic:</b> Spray <b>Chlorothalonil 75% WP (2 g/L)</b> or <b>Mancozeb (2 g/L)</b> rotated with <b>Azoxystrobin + Difenoconazole (0.75 ml/L)</b>.\n"
            "• <b>Boscalid / Fluopyram:</b> Effective in high-pressure greenhouse blocks every <b>7–10 days</b>."
        ),
        biological_detail=(
            "<b>Organic & Biological Remedies:</b>\n"
            "• <b>Bio-Fungicide:</b> Spray <b>Bacillus subtilis (5 ml/L)</b> or <b>Trichoderma harzianum (5 g/L)</b>.\n"
            "• <b>Copper + Neem:</b> Rotate <b>Copper Oxychloride (2.5 g/L)</b> with <b>Neem Oil (5 ml/L)</b>."
        ),
        preventative_detail=(
            "<b>Preventative & Canopy Hygiene:</b>\n"
            "• <b>Ventilation & Spacing:</b> Prune excessive foliage inside dense indeterminate tomato rows.\n"
            "• <b>Crop Debris Removal:</b> Remove all tomato vines post-harvest; rotate 2+ years."
        ),
        summary_advice="Improve lower canopy airflow and rotate Chlorothalonil/Mancozeb with Azoxystrobin + Difenoconazole every 7–10 days.",
        spray_formula={"chemical_name": "Chlorothalonil / Azoxystrobin", "chemical_per_acre": 400, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Bacillus subtilis / Copper", "organic_per_acre": 1000, "organic_unit": "ml"},
    ),
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": _disease_entry(
        crop="Tomato",
        disease_label="Tomato Yellow Leaf Curl Virus (TYLCV)",
        pathogen="Tomato Yellow Leaf Curl Virus (Begomovirus)",
        pathogen_type="Viral (Whitefly-Transmitted)",
        severity="Critical",
        timeline="No cure for infected plants — protect healthy plants immediately via whitefly control",
        symptoms="Upward cupping/curling of young upper leaves, bright yellow leaf margins, severe stunting ('bushy broccoli-like' crown), and flower abortion with negligible fruit set.",
        differential="Upward spoon-shaped cupping + bright marginal yellowing of NEW top shoots (without powdery fuzz or necrotic spots) separates TYLCV from fungal wilts or herbicide curl.",
        isolation="URGENT: Rogue out (uproot & bag) early-infected plants immediately so whiteflies do not feed on them and transmit the virus across the entire plot.",
        chemical_detail=(
            "<b>Vector Control Plan (Fungicides & Bactericides Do NOT Cure Viruses):</b>\n"
            "• <b>Whitefly (<i>Bemisia tabaci</i>) Control:</b> Spray <b>Imidacloprid 17.8% SL (0.4 ml/L)</b>, <b>Thiamethoxam 25% WG (0.25 g/L)</b>, or <b>Diafenthiuron (1 g/L)</b>.\n"
            "• <b>Resistance Rotation:</b> Alternate systemic neonicotinoids with <b>Pyriproxyfen (1 ml/L)</b> or <b>Spirotetramat</b> targeting nymphs."
        ),
        biological_detail=(
            "<b>Organic Whitefly & Vector Management:</b>\n"
            "• <b>Neem + Sticky Traps:</b> Hang <b>Yellow Sticky Traps</b> (15–20/acre) and spray <b>Neem Oil (5 ml/L)</b> + <b>Beauveria bassiana (5 g/L)</b> on leaf undersides.\n"
            "• <b>Reflective Mulch:</b> Silver/reflective mulch repels migrating whiteflies during early crop establishment."
        ),
        preventative_detail=(
            "<b>Preventative & Nursery Hygiene:</b>\n"
            "• <b>Insect-Proof Nurseries:</b> Grow seedlings under 40–50 mesh insect net.\n"
            "• <b>TYLCV-Resistant Hybrids:</b> Plant Ty-1 / Ty-3 resistant tomato cultivars in endemic areas."
        ),
        summary_advice="Viral infection (cannot be cured by fungicides). Rogue infected plants immediately and suppress whitefly vectors with Neem, Yellow Traps, or Imidacloprid.",
        spray_formula={"chemical_name": "Imidacloprid / Thiamethoxam (Whitefly Vector)", "chemical_per_acre": 80, "chemical_unit": "ml", "water_liters_per_acre": 200, "organic_name": "Neem Oil + Beauveria bassiana", "organic_per_acre": 1000, "organic_unit": "ml"},
    ),
    "Tomato___Tomato_mosaic_virus": _disease_entry(
        crop="Tomato",
        disease_label="Tomato Mosaic Virus (ToMV)",
        pathogen="Tomato Mosaic Virus (Tobamovirus)",
        pathogen_type="Viral (Mechanical / Seed-Borne)",
        severity="Critical",
        timeline="No chemical cure — immediate sanitation halts field spread",
        symptoms="Alternating light-green and dark-green 'mosaic' mottling on leaves, leaf distortion ('fern-leaf' narrowing), and internal brown streaking on fruit.",
        differential="Light-and-dark green mottled mosaic patchwork + narrow strap-like leaflets (without whitefly upward yellow cupping) distinguishes ToMV from TYLCV and nutrient chlorosis.",
        isolation="CRITICAL: Immediately uproot and burn infected plants; wash hands thoroughly with soap and <b>skim milk (or 10% trisodium phosphate)</b> before touching healthy plants!",
        chemical_detail=(
            "<b>Sanitation & Vector Precautions (No Chemical Cure Exists):</b>\n"
            "• <b>Important:</b> Fungicides/bactericides cannot cure ToMV. Focus strictly on <b>hygiene & sanitation</b>.\n"
            "• <b>Tool Disinfection:</b> Dip pruning knives and stakes in <b>10% household bleach (1:9)</b> or <b>20% non-fat dry milk solution</b> (inactivates virus particles on contact)."
        ),
        biological_detail=(
            "<b>Organic Prevention & Worker Hygiene:</b>\n"
            "• <b>Tobacco Caution:</b> Workers handling tobacco/cigarettes must wash hands with soap + milk before touching tomato plants (TMV/ToMV survives in cured tobacco!).\n"
            "• <b>Support Healthy Neighbors:</b> Apply balanced micronutrients and seaweed bio-stimulant to un-infected rows."
        ),
        preventative_detail=(
            "<b>Preventative & Seed Security:</b>\n"
            "• <b>Certified Seed:</b> Use heat/TSP-treated or Tm-2² resistant tomato varieties.\n"
            "• <b>Crop Rotation:</b> Avoid replanting tomatoes/peppers in contaminated root debris for 2 years."
        ),
        summary_advice="Viral disease (no fungicide works). Immediately remove infected plants, disinfect tools in 10% bleach or milk, and enforce strict handwashing.",
        spray_formula={"chemical_name": "Tool Sanitizer (10% Bleach / Milk Solution)", "chemical_per_acre": 0, "chemical_unit": "ml", "water_liters_per_acre": 100, "organic_name": "20% Skim Milk Tool Dip + Seaweed Tonic", "organic_per_acre": 500, "organic_unit": "ml"},
    ),
    # Healthy entries for all 12 healthy classes
    "Apple___healthy": _make_healthy_entry("Apple"),
    "Blueberry___healthy": _make_healthy_entry("Blueberry"),
    "Cherry_(including_sour)___healthy": _make_healthy_entry("Cherry"),
    "Corn_(maize)___healthy": _make_healthy_entry("Corn (Maize)"),
    "Grape___healthy": _make_healthy_entry("Grape"),
    "Peach___healthy": _make_healthy_entry("Peach"),
    "Pepper,_bell___healthy": _make_healthy_entry("Bell Pepper"),
    "Potato___healthy": _make_healthy_entry("Potato"),
    "Raspberry___healthy": _make_healthy_entry("Raspberry"),
    "Soybean___healthy": _make_healthy_entry("Soybean"),
    "Strawberry___healthy": _make_healthy_entry("Strawberry"),
    "Tomato___healthy": _make_healthy_entry("Tomato"),
}


def get_disease_entry(disease_name: str, confidence: float) -> Dict[str, Any]:
    """Return a rich, structured agronomic entry for any of the 38 classes or a clean fallback."""
    entry = DISEASE_KB.get(disease_name)
    if entry is None:
        # Handle slight formatting mismatches (e.g., spaces vs underscores)
        norm = disease_name.strip().lower()
        for k, v in DISEASE_KB.items():
            if k.lower() == norm or k.replace("___", " - ").replace("_", " ").lower() == norm:
                entry = v
                break

    if entry is None:
        clean_name = disease_name.replace("___", " - ").replace("_", " ")
        if "healthy" in clean_name.lower():
            crop_guess = clean_name.split("-")[0].strip() or "Crop"
            entry = _make_healthy_entry(crop_guess)
        else:
            entry = _disease_entry(
                crop="Crop",
                disease_label=clean_name,
                pathogen="Fungal / Bacterial Phytopathogen",
                pathogen_type="Fungal / Bacterial",
                severity="Moderate",
                timeline="10–14 days with prompt foliar control",
                symptoms="Necrotic spots, chlorotic halos, or foliar discoloration detected on leaf lamina.",
                differential="Inspect upper vs. lower leaf surfaces with a 10x hand lens to separate fungal spores, bacterial ooze, or mite stippling.",
                isolation="Prune heavily affected leaves cleanly into a sealed disposal bag and disinfect tools.",
                chemical_detail=(
                    "<b>Recommended Broad-Spectrum Control:</b>\n"
                    "• <b>Protectant Spray:</b> Apply <b>Copper Oxychloride 50% WP (2.5 g/L)</b> or <b>Mancozeb 75% WP (2 g/L)</b>.\n"
                    "• <b>Systemic Follow-Up:</b> Rotate with <b>Azoxystrobin (1 ml/L)</b> after 10–12 days if spots persist."
                ),
                biological_detail=(
                    "<b>Organic & Biological Control:</b>\n"
                    "• <b>Neem Oil (5 ml/L)</b> with mild liquid soap emulsifier every 7 days.\n"
                    "• <b>Biocontrol:</b> Foliar spray of <b>Trichoderma viride</b> or <b>Bacillus subtilis (5 g/L)</b>."
                ),
                preventative_detail=(
                    "<b>Preventative Care:</b>\n"
                    "• Switch to morning drip irrigation, maintain proper canopy spacing, and avoid excess nitrogen."
                ),
                summary_advice="Prune affected leaves, apply Copper Oxychloride or Neem Oil, and switch to drip irrigation.",
                spray_formula={"chemical_name": "Copper Oxychloride 50% WP", "chemical_per_acre": 500, "chemical_unit": "g", "water_liters_per_acre": 200, "organic_name": "Neem Oil / Bacillus subtilis", "organic_per_acre": 1000, "organic_unit": "ml"},
            )

    clean_display = disease_name.replace("___", " — ").replace("_", " ").strip()
    return {
        "overview": f"<b>Diagnosis:</b> <b>{clean_display}</b> (Model Confidence: <b>{confidence:.1f}%</b>)\n\n{entry['overview_body']}",
        "diagnostic_procedure": entry["diagnostic_procedure"],
        "chemical": entry["chemical"],
        "biological": entry["biological"],
        "preventative": entry["preventative"],
        "advice": entry["advice"],
        "pathogen": entry["pathogen"],
        "pathogen_type": entry["pathogen_type"],
        "severity_level": entry["severity_level"],
        "recovery_timeline": entry["recovery_timeline"],
        "spray_formula": entry["spray_formula"],
    }
