import pandas as pd
import numpy as np
import torch
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from datasets import Dataset
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer,
    DataCollatorWithPadding
)
import os
import json

MODEL_NAME = "microsoft/deberta-v3-base"
OUTPUT_DIR = "./saved_model"
DATA_PATH = "./customer_tickets.csv"
MAX_LENGTH = 256
BATCH_SIZE = 8
NUM_EPOCHS = 5
LEARNING_RATE = 2e-5
WEIGHT_DECAY = 0.05


def load_and_prepare_data():
    print("Loading dataset...")
    df = pd.read_csv(DATA_PATH)
    df.columns = ["text", "label"]
    df = df.dropna()
    df["text"] = df["text"].str.strip()

    print(f"Total tickets: {len(df)}")
    print(f"Categories: {df['label'].nunique()}")
    print(f"\nCategory distribution:")
    print(df["label"].value_counts())

    label_encoder = LabelEncoder()
    df["label_id"] = label_encoder.fit_transform(df["label"])

    label_mapping = {
        int(i): label
        for i, label in enumerate(label_encoder.classes_)
    }
    print(f"\nLabel mapping: {label_mapping}")

    return df, label_encoder, label_mapping


def tokenize_data(df, tokenizer):
    print("\nTokenizing data...")

    train_df, test_df = train_test_split(
        df, test_size=0.15, random_state=42, stratify=df["label_id"]
    )

    print(f"Training samples: {len(train_df)}")
    print(f"Testing samples: {len(test_df)}")

    train_dataset = Dataset.from_pandas(
        train_df[["text", "label_id"]].reset_index(drop=True)
    )
    test_dataset = Dataset.from_pandas(
        test_df[["text", "label_id"]].reset_index(drop=True)
    )

    def tokenize_function(examples):
        return tokenizer(
            examples["text"],
            truncation=True,
            max_length=MAX_LENGTH,
            padding=False
        )

    train_tokenized = train_dataset.map(tokenize_function, batched=True)
    test_tokenized = test_dataset.map(tokenize_function, batched=True)

    train_tokenized = train_tokenized.rename_column("label_id", "labels")
    test_tokenized = test_tokenized.rename_column("label_id", "labels")

    train_tokenized.set_format(
        "torch", columns=["input_ids", "attention_mask", "labels"]
    )
    test_tokenized.set_format(
        "torch", columns=["input_ids", "attention_mask", "labels"]
    )

    return train_tokenized, test_tokenized, test_df


def compute_metrics(eval_pred):
    logits, labels = eval_pred
    predictions = np.argmax(logits, axis=-1)
    accuracy = accuracy_score(labels, predictions)
    return {"accuracy": accuracy}


def train_model(train_dataset, test_dataset, tokenizer, num_labels):
    print(f"\nLoading {MODEL_NAME}...")

    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME,
        num_labels=num_labels,
        ignore_mismatched_sizes=True
    )

    data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        eval_strategy="epoch",
        save_strategy="epoch",
        learning_rate=LEARNING_RATE,
        per_device_train_batch_size=BATCH_SIZE,
        per_device_eval_batch_size=BATCH_SIZE,
        num_train_epochs=NUM_EPOCHS,
        weight_decay=WEIGHT_DECAY,
        load_best_model_at_end=True,
        metric_for_best_model="accuracy",
        logging_steps=10,
        report_to="none",
        use_cpu=not torch.cuda.is_available()
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=test_dataset,
        processing_class=tokenizer,
        data_collator=data_collator,
        compute_metrics=compute_metrics
    )

    print("\nStarting training...")
    print(f"Device: {'GPU' if torch.cuda.is_available() else 'CPU'}")
    print(f"Epochs: {NUM_EPOCHS}")
    print(f"Batch size: {BATCH_SIZE}")
    print("-" * 50)

    trainer.train()
    return trainer, model


def evaluate_model(trainer, test_dataset, test_df, label_mapping):
    print("\nEvaluating model...")
    predictions = trainer.predict(test_dataset)
    pred_labels = np.argmax(predictions.predictions, axis=-1)
    true_labels = test_df["label_id"].values

    accuracy = accuracy_score(true_labels, pred_labels)
    print(f"\nOverall Accuracy: {accuracy * 100:.1f}%")

    target_names = [label_mapping[i] for i in range(len(label_mapping))]
    print("\nDetailed Classification Report:")
    print(classification_report(
        true_labels,
        pred_labels,
        target_names=target_names
    ))


def save_model(model, tokenizer, label_mapping):
    print(f"\nSaving model to {OUTPUT_DIR}...")
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    model.save_pretrained(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)

    with open(os.path.join(OUTPUT_DIR, "label_mapping.json"), "w") as f:
        json.dump(label_mapping, f, indent=2)

    print("Model saved successfully!")
    print(f"Files saved in: {OUTPUT_DIR}/")


def main():
    print("=" * 50)
    print("  DEBERTA-V3 FINE-TUNING FOR TICKET CLASSIFICATION")
    print("=" * 50)

    df, label_encoder, label_mapping = load_and_prepare_data()

    print(f"\nLoading tokenizer from {MODEL_NAME}...")
    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME,
        use_fast=False
    )

    train_dataset, test_dataset, test_df = tokenize_data(df, tokenizer)

    trainer, model = train_model(
        train_dataset,
        test_dataset,
        tokenizer,
        num_labels=len(label_mapping)
    )

    evaluate_model(trainer, test_dataset, test_df, label_mapping)
    save_model(model, tokenizer, label_mapping)

    print("\n" + "=" * 50)
    print("  TRAINING COMPLETE")
    print("=" * 50)
    print(f"Model saved to: {OUTPUT_DIR}/")
    print("You can now start the server with: uvicorn main:app --reload")


if __name__ == "__main__":
    main()