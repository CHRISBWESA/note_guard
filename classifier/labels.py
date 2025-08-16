# classifier/labels.py

# List of classes your model predicts (update to match your trained model)
CLASS_NAMES = [
    "1Hundrednote",
    "2Hundrednote",
    "2Thousandnote",
    "5Hundrednote",
    "Fiftynote",
    "Tennote",
    "Twentynote",
]

# Pretty labels for user-friendly display
PRETTY_LABELS = {
    "1Hundrednote": "₹100 Note",
    "2Hundrednote": "₹200 Note",
    "2Thousandnote": "₹2000 Note",
    "5Hundrednote": "₹500 Note",
    "Fiftynote": "₹50 Note",
    "Tennote": "₹10 Note",
    "Twentynote": "₹20 Note",
    # Label for non-money / low-confidence cases
    "Not Money": "Not a Banknote",
}

# Optional: label key for "not money" (used in inference.py threshold logic)
NOT_MONEY_KEY = "Not Money"
