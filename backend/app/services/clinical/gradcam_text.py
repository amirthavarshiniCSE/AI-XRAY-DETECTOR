"""Plain-language description of a heatmap."""


def gradcam_text(gradcam: dict) -> str:
    if gradcam.get("note"):
        return gradcam["note"]
    if not gradcam["informative"]:
        return f"No region of the image positively influenced the score for {gradcam['target_label']}."
    kind = "predicted finding" if gradcam["target_is_finding"] else "highest-scoring category (below threshold)"
    return (
        f"The heatmap explains the {kind} \"{gradcam['target_label']}\". Warm colours mark areas that "
        f"most influenced this score; the strongest influence is in the {gradcam['region']}. "
        "On a standard frontal view the image's left side is the patient's right. "
        "The heatmap shows model attention only; it does not outline or confirm disease."
    )
