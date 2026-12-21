"""A short training exercise using only synthetic 3D volumes, not research data."""
import torch
from torch import nn


def main():
    if not torch.cuda.is_available():
        raise SystemExit("Start this example in a GPU allocation with PyTorch.")
    torch.manual_seed(7)
    model = nn.Sequential(
        nn.Conv3d(1, 4, 3, padding=1),
        nn.ReLU(),
        nn.Conv3d(4, 1, 1),
    ).to("cuda")
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    volume = torch.randn(2, 1, 24, 24, 24, device="cuda")
    target = (volume > 0).float()
    loss_fn = nn.BCEWithLogitsLoss()
    for step in range(1, 11):
        optimizer.zero_grad(set_to_none=True)
        loss = loss_fn(model(volume), target)
        loss.backward()
        optimizer.step()
        print(f"Step {step:02d} | loss {loss.item():.4f}", flush=True)


if __name__ == "__main__":
    main()
