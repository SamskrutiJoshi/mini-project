# model_training/train.py
import argparse
from pathlib import Path
import torch
from torch import nn, optim
from torchvision import transforms, datasets, models
from torch.utils.data import DataLoader
from tqdm import tqdm

def get_args():
    p = argparse.ArgumentParser()
    p.add_argument('--data-dir', required=True)
    p.add_argument('--out', default='../backend/model.pth')
    p.add_argument('--epochs', type=int, default=8)
    p.add_argument('--batch-size', type=int, default=16)
    p.add_argument('--lr', type=float, default=1e-4)
    p.add_argument('--img-size', type=int, default=224)
    p.add_argument('--gpu', action='store_true')
    return p.parse_args()

def make_loaders(data_dir, img_size, batch_size):
    train_tf = transforms.Compose([
        transforms.Resize((img_size,img_size)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
        transforms.ToTensor(),
        transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
    ])
    val_tf = transforms.Compose([
        transforms.Resize((img_size,img_size)),
        transforms.ToTensor(),
        transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
    ])
    full = datasets.ImageFolder(data_dir, transform=train_tf)
    total = len(full)
    val_size = int(0.15 * total)
    train_size = total - val_size
    train_set, val_set = torch.utils.data.random_split(full, [train_size, val_size])
    train_set.dataset.transform = train_tf
    val_set.dataset.transform = val_tf
    train_loader = DataLoader(train_set, batch_size=batch_size, shuffle=True, num_workers=4)
    val_loader = DataLoader(val_set, batch_size=batch_size, shuffle=False, num_workers=2)
    return train_loader, val_loader, full.classes

def train(args):
    train_loader, val_loader, classes = make_loaders(args.data_dir, args.img_size, args.batch_size)
    device = torch.device('cuda' if (args.gpu and torch.cuda.is_available()) else 'cpu')
    model = models.resnet18(pretrained=True)
    num_ftrs = model.fc.in_features
    model.fc = nn.Linear(num_ftrs, len(classes))
    model = model.to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=args.lr)

    best_acc = 0.0
    for epoch in range(1, args.epochs+1):
        model.train()
        running = 0.0
        for x,y in tqdm(train_loader, desc=f"Epoch {epoch}"):
            x = x.to(device); y = y.to(device)
            optimizer.zero_grad()
            out = model(x)
            loss = criterion(out,y)
            loss.backward()
            optimizer.step()
            running += loss.item() * x.size(0)
        epoch_loss = running / len(train_loader.dataset)

        # validate
        model.eval()
        correct = 0; total = 0
        with torch.no_grad():
            for x,y in val_loader:
                x = x.to(device); y = y.to(device)
                out = model(x)
                _,preds = torch.max(out,1)
                correct += (preds==y).sum().item()
                total += y.size(0)
        val_acc = correct/total
        print(f"Epoch {epoch}: loss={epoch_loss:.4f} val_acc={val_acc:.4f}")
        if val_acc > best_acc:
            best_acc = val_acc
            torch.save({'model_state_dict': model.state_dict(), 'classes': classes}, args.out)
            print("Saved model:", args.out)
    print("Best val acc:", best_acc)

if __name__ == "__main__":
    args = get_args()
    train(args)
