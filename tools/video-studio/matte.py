"""Generate frame-aligned alpha PNG foregrounds using MediaPipe Selfie Segmentation."""
from pathlib import Path
import cv2, mediapipe as mp, numpy as np
def generate(source:Path,out:Path):
    out.mkdir(parents=True,exist_ok=True)
    cap=cv2.VideoCapture(str(source))
    if not cap.isOpened(): raise RuntimeError("Cannot open source")
    i=0
    with mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=1) as segmenter:
        while True:
            ok,frame=cap.read()
            if not ok: break
            i+=1
            rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
            mask=segmenter.process(rgb).segmentation_mask
            alpha=np.clip((mask-.15)/.7,0,1)
            bgra=cv2.cvtColor(frame,cv2.COLOR_BGR2BGRA)
            bgra[:,:,3]=(alpha*255).astype(np.uint8)
            if not cv2.imwrite(str(out/f"{i:06d}.png"),bgra): raise RuntimeError("Failed to write mask")
    cap.release()
    if not i: raise RuntimeError("No frames decoded")
    return i
