"""Fabrique le post du jour : media/AAAA-MM-JJ/video.mp4 et post.json.
Usage : python3 -I kit/make_day.py [AAAA-MM-JJ] [--theme N]
Le sujet tourne sur les 14 thèmes de themes.json, à partir du 16 décembre 2026."""
import json, os, sys, subprocess, datetime, shutil
KIT = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(KIT)
args = [a for a in sys.argv[1:] if not a.startswith('--')]
day = datetime.date.fromisoformat(args[0]) if args else datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).date()
themes = json.load(open(os.path.join(KIT, 'themes.json'), encoding='utf-8'))
idx = (day - datetime.date(2026, 12, 16)).days % len(themes)
if '--theme' in sys.argv: idx = int(sys.argv[sys.argv.index('--theme') + 1]) % len(themes)
th = themes[idx]
build = os.path.join(KIT, 'build'); shutil.rmtree(build, ignore_errors=True); os.makedirs(build)
tpl = open(os.path.join(KIT, 'template.html'), encoding='utf-8').read()
open(os.path.join(build, 'page.html'), 'w', encoding='utf-8').write(tpl.replace('__THEME__', json.dumps(th, ensure_ascii=False).replace('<', '\\u003c')))
subprocess.run(['node', os.path.join(KIT, 'render.js'), os.path.join(build, 'page.html'), build], check=True)
subprocess.run([sys.executable, '-I', os.path.join(KIT, 'audio.py'), os.path.join(build, 'son.wav'), str(idx + 3)], check=True)
outdir = os.path.join(ROOT, 'media', day.isoformat()); os.makedirs(outdir, exist_ok=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(build, 'list.txt'), '-c', 'copy', os.path.join(build, 'v.mp4')], check=True)
tmp = os.path.join(outdir, 'video.tmp.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(build, 'v.mp4'), '-i', os.path.join(build, 'son.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp], check=True)
os.replace(tmp, os.path.join(outdir, 'video.mp4'))
tags = ' '.join('#' + t for t in th['tags'] + ['autoservice', 'autoservicepro'])
post = {"date": day.isoformat(), "theme": th['id'],
        "video_url": "https://raw.githubusercontent.com/elbenzarti000-web/auto-service-media/main/media/%s/video.mp4" % day.isoformat(),
        "caption": th['caption'] + ' Télécharge Auto Service PRO.\n\n' + tags,
        "youtube_title": (th['title'] + ' #shorts')[:100],
        "youtube_description": th['caption'] + '\n\nAuto Service PRO : votre voiture entre de bonnes mains !\n\n' + tags,
        "x_text": th['x'] + ' #AutoService'}
json.dump(post, open(os.path.join(outdir, 'post.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
shutil.rmtree(build, ignore_errors=True)
print(json.dumps(post, ensure_ascii=False, indent=2))
