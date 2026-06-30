# =============================================================================
# DistilBERT Fine-Tuning — run this on Kaggle (free T4 GPU)
# Fully self-contained: downloads the dataset itself, no upload needed.
#
# How to use:
#   1. kaggle.com -> Create -> New Notebook
#   2. Right panel: Settings -> Accelerator -> GPU T4 x2 (or x1)
#      Right panel: Settings -> Internet -> On (should be on by default)
#   3. Copy each "# %% [Cell N]" block below into its own notebook cell
#      (click "+ Code" to add a cell). Keeps output readable per step.
#   4. Run all cells top to bottom. Training takes ~10-20 min on T4.
#   5. Last cell zips the trained model -> download it from the Output
#      tab (right panel) or the /kaggle/working file browser (left panel).
# =============================================================================

# %% [Cell 1] Install dependencies
# !pip install -q transformers datasets scikit-learn accelerate

# %% [Cell 2] Imports
import json
import shutil
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.metrics import f1_score, classification_report
from sklearn.model_selection import train_test_split

import torch
from datasets import Dataset, load_dataset
from transformers import (
    DistilBertTokenizerFast,
    DistilBertForSequenceClassification,
    TrainingArguments,
    Trainer,
    DataCollatorWithPadding,
    EarlyStoppingCallback,
)

# %% [Cell 3] Config
HF_DATASET = "bitext/Bitext-customer-support-llm-chatbot-training-dataset"
MODEL_NAME = "distilbert-base-uncased"
OUTPUT_DIR = Path("/kaggle/working/distilbert_ticket_classifier")
MAX_LEN = 128
BATCH_SIZE = 32
EPOCHS = 5
LR = 2e-5
SEED = 42

# %% [Cell 4] Download + prepare data (runs inside Kaggle, no upload needed)
raw = load_dataset(HF_DATASET, split="train")
df = raw.to_pandas()[["utterance", "category"]]
df.columns = ["text", "label"]
df["text"] = df["text"].str.strip()
df = df[df["text"].str.len() > 0].reset_index(drop=True)

labels = sorted(df["label"].unique().tolist())
label2id = {l: i for i, l in enumerate(labels)}
id2label = {i: l for l, i in label2id.items()}
df["label_id"] = df["label"].map(label2id)
num_labels = len(labels)

train_df, temp_df = train_test_split(df, test_size=0.2, stratify=df["label_id"], random_state=SEED)
val_df, test_df = train_test_split(temp_df, test_size=0.5, stratify=temp_df["label_id"], random_state=SEED)

print(f"Labels ({num_labels}): {labels}")
print(f"Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}")

# %% [Cell 5] Tokenize
tokenizer = DistilBertTokenizerFast.from_pretrained(MODEL_NAME)

def tokenize(batch):
    return tokenizer(batch["text"], truncation=True, max_length=MAX_LEN)

def to_hf_dataset(df):
    ds = Dataset.from_pandas(df[["text", "label_id"]].rename(columns={"label_id": "labels"}).reset_index(drop=True))
    return ds.map(tokenize, batched=True).remove_columns(["text"])

train_ds = to_hf_dataset(train_df)
val_ds   = to_hf_dataset(val_df)
test_ds  = to_hf_dataset(test_df)

# %% [Cell 6] Model
model = DistilBertForSequenceClassification.from_pretrained(
    MODEL_NAME,
    num_labels=num_labels,
    id2label=id2label,
    label2id=label2id,
)

# %% [Cell 7] Metrics function
def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)
    return {
        "f1_macro":    f1_score(labels, preds, average="macro"),
        "f1_weighted": f1_score(labels, preds, average="weighted"),
    }

# %% [Cell 8] Training
args = TrainingArguments(
    output_dir=str(OUTPUT_DIR),
    num_train_epochs=EPOCHS,
    per_device_train_batch_size=BATCH_SIZE,
    per_device_eval_batch_size=BATCH_SIZE,
    learning_rate=LR,
    weight_decay=0.01,
    warmup_ratio=0.1,
    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
    metric_for_best_model="f1_macro",
    greater_is_better=True,
    seed=SEED,
    report_to="none",
)

trainer = Trainer(
    model=model,
    args=args,
    train_dataset=train_ds,
    eval_dataset=val_ds,
    tokenizer=tokenizer,
    data_collator=DataCollatorWithPadding(tokenizer),
    compute_metrics=compute_metrics,
    callbacks=[EarlyStoppingCallback(early_stopping_patience=2)],
)

trainer.train()

# %% [Cell 9] Evaluate on test set
print("\n=== Test Set Results ===")
preds_output = trainer.predict(test_ds)
preds = np.argmax(preds_output.predictions, axis=-1)
test_labels = preds_output.label_ids
print(classification_report(test_labels, preds, target_names=list(id2label.values())))
print(f"Macro F1:    {f1_score(test_labels, preds, average='macro'):.4f}")
print(f"Weighted F1: {f1_score(test_labels, preds, average='weighted'):.4f}")

# %% [Cell 10] Save model + zip for download
trainer.save_model(str(OUTPUT_DIR))
tokenizer.save_pretrained(str(OUTPUT_DIR))
(OUTPUT_DIR / "label2id.json").write_text(json.dumps(label2id, indent=2))
(OUTPUT_DIR / "id2label.json").write_text(json.dumps(id2label, indent=2))

zip_path = shutil.make_archive("/kaggle/working/distilbert_model", "zip", str(OUTPUT_DIR))
print(f"\nModel saved to {OUTPUT_DIR}")
print(f"Zipped to {zip_path}")
print("Download 'distilbert_model.zip' from the Output tab (right panel) or /kaggle/working in the file browser (left panel).")
print("Unzip it locally into:  ticket_classifier/model/")
