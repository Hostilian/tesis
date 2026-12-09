"""Normalize and transcribe a locally owned clip; write an editable storyboard."""
import argparse, json, pathlib, subprocess
P=pathlib.Path(__file__).resolve().parent
def run(*args):
    subprocess.run([str(x) for x in args],check=True)
def main():
    a=argparse.ArgumentParser()
    a.add_argument("input",type=pathlib.Path)
    a.add_argument("--title",default="EDIT THIS TITLE")
    a.add_argument("--model",default="base")
    a.add_argument("--matte",action="store_true")
    a.add_argument("--overwrite",action="store_true",help="Replace the existing local project only when explicitly selected")
    args=a.parse_args()
    if (P/"project.json").exists() and not args.overwrite: raise FileExistsError("Local project exists; back it up or explicitly select --overwrite.")
    media=P/"public"/"media"; media.mkdir(parents=True,exist_ok=True)
    source=media/"source.mp4"
    if source.resolve()==args.input.resolve(): raise ValueError("Choose original input, not generated source.")
    run("ffmpeg","-y","-i",args.input,"-vf","fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,curves=all='0/0.04 0.5/0.49 1/0.94',eq=saturation=0.85,vignette=PI/7","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac",source)
    frames=int(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=nb_frames","-of","default=nw=1:nk=1",str(source)],text=True).strip()); duration=frames/30
    from faster_whisper import WhisperModel
    model=WhisperModel(args.model,device="cpu",compute_type="int8")
    segments,info=model.transcribe(str(source),word_timestamps=True,vad_filter=True)
    words=[]; shots=[]; transcript=[]
    for s in segments:
        transcript.append(s.text.strip())
        shots.append({"start":s.start,"end":s.end,"type":"talk","note":s.text.strip()})
        words.extend({"text":w.word.strip(),"start":w.start,"end":w.end} for w in (s.words or []) if w.start is not None and w.end is not None)
    if args.matte:
        from matte import generate
        count=generate(source,media/"matte")
        if count!=frames: raise RuntimeError(f'Matte frame count {count} != video {frames}')
    project={"title":args.title,"subtitle":"EDIT THIS SUBTITLE","duration":duration,"source":"media/source.mp4","mattePrefix":"media/matte" if args.matte else None,"screenshot":None,"words":words,"shots":shots,"wall":[],"zoom":1.04,"transcript":" ".join(transcript),"summary":" ".join(transcript[i] for i in sorted(set([0,len(transcript)//2,len(transcript)-1]))) if transcript else "","review":"Review the extractive summary, select hook, check transcript and approve storyboard before rendering."}
    (P/"project.json").write_text(json.dumps(project,indent=2,ensure_ascii=False),encoding="utf-8")
    lines=["# Storyboard draft","","## Extractive summary",project["summary"] or "(No speech detected)","","## Shot list",""]
    lines += [f"- {s['start']:.2f}–{s['end']:.2f}s | {s['type']} | {s['note']}" for s in shots]
    lines += ["","## Editorial checklist","- [ ] Verify transcript and summary","- [ ] Select hook and title","- [ ] Review cutaways and source rights","- [ ] Preview caption timing and foreground masks"]
    (P/"storyboard.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print("Review project.json and storyboard.md before rendering; summary is an extractive draft.")
if __name__=="__main__":main()
