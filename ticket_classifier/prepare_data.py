"""
Downloads the Bitext customer-support dataset from HuggingFace Hub and saves
a cleaned CSV to ticket_classifier/data/.

Dataset: bitext/Bitext-customer-support-llm-chatbot-training-dataset
  ~27,000 rows, 11 categories (ACCOUNT, CANCELLATION, CONTACT, etc.)

Usage:  python prepare_data.py
"""

import json
from pathlib import Path

import pandas as pd
from datasets import load_dataset
from sklearn.model_selection import train_test_split

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

DATASET_NAME = "bitext/Bitext-customer-support-llm-chatbot-training-dataset"
TEXT_COL = "utterance"
LABEL_COL = "category"
RANDOM_SEED = 42


def main():
    print(f"Downloading {DATASET_NAME} ...")
    raw = load_dataset(DATASET_NAME, split="train")
    df = raw.to_pandas()[[TEXT_COL, LABEL_COL]]
    df.columns = ["text", "label"]
    df["text"] = df["text"].str.strip()
    df = df[df["text"].str.len() > 0].reset_index(drop=True)

    print(f"Total samples: {len(df)}")
    print("Category distribution:")
    print(df["label"].value_counts().to_string())

    # Save label-to-id mapping
    labels = sorted(df["label"].unique().tolist())
    label2id = {l: i for i, l in enumerate(labels)}
    id2label = {i: l for l, i in label2id.items()}
    df["label_id"] = df["label"].map(label2id)

    (DATA_DIR / "label2id.json").write_text(json.dumps(label2id, indent=2))
    (DATA_DIR / "id2label.json").write_text(json.dumps(id2label, indent=2))
    print(f"\nSaved {len(labels)} labels: {labels}")

    # Stratified split: train / val / test
    train_df, temp_df = train_test_split(
        df, test_size=0.2, stratify=df["label_id"], random_state=RANDOM_SEED
    )
    val_df, test_df = train_test_split(
        temp_df, test_size=0.5, stratify=temp_df["label_id"], random_state=RANDOM_SEED
    )

    train_df.to_csv(DATA_DIR / "train.csv", index=False)
    val_df.to_csv(DATA_DIR / "val.csv", index=False)
    test_df.to_csv(DATA_DIR / "test.csv", index=False)

    print(f"\nSplit sizes — train: {len(train_df)}, val: {len(val_df)}, test: {len(test_df)}")
    print(f"Files saved to {DATA_DIR}")


if __name__ == "__main__":
    main()
