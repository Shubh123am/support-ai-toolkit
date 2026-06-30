"""
Local CPU inference with the fine-tuned DistilBERT classifier.

After downloading the trained model from Kaggle and placing it in
ticket_classifier/model/, run:

    python infer.py --text "I can't log in to my account"
    python infer.py          # interactive loop
"""

import argparse
from pathlib import Path

import torch
from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification

MODEL_DIR = Path(__file__).parent / "model"
MAX_LEN = 128


def load_model():
    if not MODEL_DIR.exists():
        raise FileNotFoundError(
            f"No model found at {MODEL_DIR}.\n"
            "Run the Kaggle training notebook first and copy the output here."
        )
    tokenizer = DistilBertTokenizerFast.from_pretrained(str(MODEL_DIR))
    model = DistilBertForSequenceClassification.from_pretrained(str(MODEL_DIR))
    model.eval()
    return tokenizer, model


def predict(text: str, tokenizer, model) -> tuple[str, float]:
    inputs = tokenizer(
        text, return_tensors="pt", truncation=True, max_length=MAX_LEN, padding=True
    )
    with torch.no_grad():
        logits = model(**inputs).logits
    probs = torch.softmax(logits, dim=-1)
    pred_id = probs.argmax().item()
    confidence = probs[0][pred_id].item()
    label = model.config.id2label[pred_id]
    return label, confidence


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", "-t", type=str, default=None)
    args = parser.parse_args()

    print("Loading classifier model ...")
    tokenizer, model = load_model()

    if args.text:
        label, conf = predict(args.text, tokenizer, model)
        print(f"Category: {label}  (confidence: {conf:.2%})")
        return

    print("Ready! Enter ticket text to classify. Ctrl+C to exit.\n")
    while True:
        try:
            text = input("Ticket: ").strip()
            if not text:
                continue
            label, conf = predict(text, tokenizer, model)
            print(f"  -> Category: {label}  (confidence: {conf:.2%})\n")
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
