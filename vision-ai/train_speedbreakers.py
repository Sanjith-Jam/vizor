"""Train a separate one-class speed breaker detector; keep pothole weights intact."""
import argparse
import json
from pathlib import Path
import yaml
from ultralytics import YOLO

def main():
    parser=argparse.ArgumentParser(__doc__)
    parser.add_argument('--epochs',type=int,default=100)
    parser.add_argument('--imgsz',type=int,default=320)
    parser.add_argument('--device',default='cpu')
    parser.add_argument('--batch',type=int,default=8)
    parser.add_argument('--freeze',type=int,default=0)
    parser.add_argument('--model',default='yolov8n.pt')
    parser.add_argument('--project',type=Path,default=Path(__file__).resolve().parents[1]/'output/speedbreakers')
    args=parser.parse_args()
    root=Path(__file__).resolve().parent/'datasets/speedbreakers'
    data=yaml.safe_load((root/'data.yaml').read_text())
    data['path']=str(root)
    args.project.mkdir(parents=True,exist_ok=True)
    resolved=args.project/'data-resolved.yaml'
    resolved.write_text(yaml.safe_dump(data))
    model=YOLO(args.model)
    model.train(data=str(resolved),epochs=args.epochs,imgsz=args.imgsz,device=args.device,
                batch=args.batch,freeze=args.freeze,workers=0,seed=42,project=str(args.project),
                name='speedbreaker',patience=20,plots=False,fliplr=0.5,flipud=0,mosaic=0,
                degrees=5,amp=False)
    best=Path(model.trainer.best)
    trained=YOLO(str(best))
    val=trained.val(data=str(resolved),split='val',imgsz=args.imgsz,device=args.device,plots=False)
    report={'weights':str(best),'class_names':trained.names,'epochs_requested':args.epochs,
            'epochs_completed':model.trainer.epoch+1,'validation':val.results_dict,
            'limitation':'Exploratory detector trained on a small, provisionally annotated dataset. Validation is one separate road scene; test is one supplied scene. No real-world reliability claim. Default runtime confidence 0.5 is not calibrated.'}
    (args.project/'training_report.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
