"""General, non-prescriptive wording per finding. No medication or treatment advice."""

_GENERIC = ("A pattern the model associates with this category.",
            "Radiologist review of the image and correlation with symptoms and history.")

# label (normalised) -> (what the term means, suggested follow-up)
_FINDINGS = {
    "atelectasis": ("Partial collapse or reduced inflation of lung tissue.",
                    "Radiologist review; clinical correlation and comparison with earlier imaging."),
    "cardiomegaly": ("An enlarged appearance of the heart shadow.",
                     "Radiologist review; the clinician may consider cardiac assessment. "
                     "The X-ray projection can affect apparent heart size."),
    "effusion": ("Fluid in the space around the lung.",
                 "Radiologist review; the clinician may consider further imaging such as ultrasound."),
    "infiltration": ("An area of increased density in lung tissue.",
                     "Radiologist review and correlation with symptoms and laboratory findings."),
    "mass": ("A larger focal opacity.",
             "Prompt radiologist review; further imaging such as CT is often considered."),
    "nodule": ("A small, rounded focal opacity.",
               "Radiologist review; comparison with earlier imaging and possible further imaging."),
    "pneumonia": ("An appearance compatible with lung infection.",
                  "Prompt clinical assessment and correlation with symptoms and laboratory findings."),
    "pneumothorax": ("Air in the space around the lung.",
                     "URGENT: arrange immediate review by a clinician; this can be time-critical."),
    "consolidation": ("Air spaces filled with fluid or other material.",
                      "Prompt radiologist review and clinical correlation."),
    "edema": ("Fluid accumulation within the lungs.",
              "Prompt clinical assessment, including cardiac and respiratory status."),
    "emphysema": ("Over-inflation consistent with damaged air sacs.",
                  "Radiologist review; the clinician may consider lung function testing."),
    "fibrosis": ("Scarring of lung tissue.", "Radiologist review; further imaging may be considered."),
    "pleuralthickening": ("Thickening of the lining around the lung.",
                          "Radiologist review and comparison with earlier imaging."),
    "hernia": ("Abdominal contents appearing above the diaphragm.", "Radiologist review and clinical correlation."),
    "lungopacity": ("A non-specific area of increased density.", "Radiologist review and clinical correlation."),
    "fracture": ("A possible break in a visible bone.", "Prompt clinical assessment and radiologist review."),
    "covid19": ("A pattern the model associates with COVID-19. An X-ray cannot confirm infection.",
                "Clinical assessment and laboratory testing."),
    "tuberculosis": ("A pattern the model associates with tuberculosis. An X-ray cannot confirm infection.",
                     "Prompt clinical assessment and laboratory testing."),
}
_ALIASES = {"pleuraleffusion": "effusion", "covid": "covid19", "tb": "tuberculosis"}
