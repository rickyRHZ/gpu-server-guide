"""Run inside a GPU allocation with a CUDA-enabled build of PyTorch."""
import torch


def main():
    if not torch.cuda.is_available():
        raise SystemExit("No CUDA device. Check the job allocation and Python environment.")
    x = torch.ones((128, 128), device="cuda")
    if (x @ x).sum().item() != 128 ** 3:
        raise SystemExit("Unexpected matrix product.")
    print("GPU check passed")


if __name__ == "__main__":
    main()
