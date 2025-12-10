"""
Training Script
PyTorch Lightning trainer setup
"""
import logging
import hydra
from omegaconf import DictConfig, OmegaConf
import torch
from pytorch_lightning import Trainer
from pytorch_lightning.callbacks import ModelCheckpoint, EarlyStopping
from pytorch_lightning.loggers import MLflowLogger
import mlflow

from src.data.dataset import create_dataloaders
from src.models.fusion_model import FusionLightningModule

logger = logging.getLogger(__name__)


@hydra.main(config_path="src/configs", config_name="default", version_base=None)
def train(cfg: DictConfig):
    """Main training function"""
    logger.info(f"Config:\n{OmegaConf.to_yaml(cfg)}")

    # Set random seed
    torch.manual_seed(cfg.seed)

    # Create dataloaders
    train_loader, val_loader = create_dataloaders(
        train_path=cfg.data.train_path,
        val_path=cfg.data.val_path,
        batch_size=cfg.training.batch_size,
        num_workers=cfg.training.num_workers,
    )

    # Create model
    model = FusionLightningModule(cfg)

    # Logger
    mlflow_logger = MLflowLogger(
        experiment_name="mhpp-house-price-prediction",
        tracking_uri=cfg.mlflow.tracking_uri,
    )

    # Callbacks
    checkpoint = ModelCheckpoint(
        dirpath=cfg.training.checkpoint_dir,
        monitor="val_loss",
        mode="min",
        save_top_k=3,
    )

    early_stopping = EarlyStopping(
        monitor="val_loss",
        patience=cfg.training.early_stopping_patience,
        mode="min",
    )

    # Trainer
    trainer = Trainer(
        max_epochs=cfg.training.epochs,
        gpus=cfg.training.gpus,
        logger=mlflow_logger,
        callbacks=[checkpoint, early_stopping],
        log_every_n_steps=cfg.training.log_every_n_steps,
        precision=cfg.training.precision,
    )

    # Train
    trainer.fit(model, train_loader, val_loader)

    # Log model to MLflow
    mlflow.pytorch.log_model(model, "model")


if __name__ == "__main__":
    train()
