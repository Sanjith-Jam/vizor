"""Choose confidence on validation only; evaluate the test split once at that value."""
import argparse,json
from pathlib import Path
from ultralytics import YOLO

def iou(a,b):
    inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return inter/max(1e-12,(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-inter)

def score(samples,threshold):
    tp=fp=fn=0
    for predictions,truth in samples:
        used=set()
        for box,conf in sorted(predictions,key=lambda p:-p[1]):
            if conf<threshold:continue
            options=[(iou(box,t),i) for i,t in enumerate(truth) if i not in used]
            match=max(options,default=(0,-1))
            if match[0]>=0.5:tp+=1;used.add(match[1])
            else:fp+=1
        fn+=len(truth)-len(used)
    precision=tp/(tp+fp) if tp+fp else 0
    recall=tp/(tp+fn) if tp+fn else 0
    return dict(tp=tp,fp=fp,fn=fn,precision=precision,recall=recall,
                f1=2*precision*recall/(precision+recall) if precision+recall else 0)

def collect(model,root,split,imgsz):
    samples=[]
    for line in (root/f'{split}.txt').read_text().splitlines():
        path=root/line
        result=model.predict(str(path),conf=0.01,imgsz=imgsz,device='cpu',verbose=False)[0]
        h,w=result.orig_shape
        preds=[([float(v) for v in box.xyxyn[0]],float(box.conf[0])) for box in result.boxes]
        truth=[]
        for label in (root/'labels'/f'{path.stem}.txt').read_text().splitlines():
            _,cx,cy,bw,bh=map(float,label.split())
            truth.append([cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2])
        samples.append((preds,truth))
    return samples

def main():
    p=argparse.ArgumentParser(__doc__);p.add_argument('--model',required=True,type=Path);p.add_argument('--imgsz',type=int,default=320)
    args=p.parse_args();root=Path(__file__).resolve().parent/'datasets/speedbreakers';model=YOLO(str(args.model))
    val=collect(model,root,'val',args.imgsz)
    sweep=[{'conf':n/100,**score(val,n/100)} for n in range(5,96,5)]
    best=max(sweep,key=lambda s:(s['f1'],s['conf']))
    report={'calibrated_conf_threshold':best['conf'],'imgsz':args.imgsz,'confidence_sweep':sweep,
            'validation_at_selected_conf':best,'test_at_selected_conf':score(collect(model,root,'test',args.imgsz),best['conf']),
            'matching':'One-to-one matching at IoU >= 0.5; duplicates are false positives',
            'limitation':'Only 7 validation frames from one scene and 1 test image. Provisional labels; insufficient for deployment.'}
    (args.model.parent/'model_metadata.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))

if __name__=='__main__':main()
