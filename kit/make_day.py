"""Fabrique le post du jour : media/AAAA-MM-JJ/video.mp4 et post.json.
Usage : python3 -I kit/make_day.py [AAAA-MM-JJ] [--theme N] [--theme-file F] [--name DOSSIER] [--photo] [--no-video] [--texts-only]
--theme-file F : sujet libre (même format qu'une entrée de themes.json), écrit par un agent.
--name DOSSIER : dossier de sortie sous media/ (par défaut la date).
--photo : fabrique aussi photo.jpg (1080x1350). --no-video : pas de vidéo.
Le sujet tourne sur les 14 thèmes de themes.json, à partir du 16 décembre 2026.
--texts-only refait seulement post.json, sans toucher à la vidéo."""
import json, os, sys, subprocess, datetime, shutil
KIT = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(KIT)
APPLE = 'https://apps.apple.com/fr/app/autoservicepro/id6760113642'
PLAY = 'https://play.google.com/store/apps/details?id=app.emergent.proadminbuild0d6c5d7e'
SITE = 'https://pro-admin-build.emergent.host/'
LINKS = 'iPhone : ' + APPLE + '\nAndroid : ' + PLAY + '\nSite : ' + SITE

def opt(k):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
skip = {opt(k) for k in ('--theme', '--theme-file', '--name') if opt(k)}
args = [a for a in sys.argv[1:] if not a.startswith('--') and a not in skip]
day = datetime.date.fromisoformat(args[0]) if args else datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).date()
themes = json.load(open(os.path.join(KIT, 'themes.json'), encoding='utf-8'))
idx = (day - datetime.date(2026, 12, 16)).days % len(themes)
if '--theme' in sys.argv: idx = int(sys.argv[sys.argv.index('--theme') + 1]) % len(themes)
th = json.load(open(opt('--theme-file'), encoding='utf-8')) if opt('--theme-file') else themes[idx]
name = opt('--name') or day.isoformat()
outdir = os.path.join(ROOT, 'media', name); os.makedirs(outdir, exist_ok=True)

def run(cmd): subprocess.run(cmd, check=True)

if '--texts-only' not in sys.argv and '--no-video' not in sys.argv:
    build = os.path.join(KIT, 'build'); shutil.rmtree(build, ignore_errors=True); os.makedirs(build)
    tpl = open(os.path.join(KIT, 'template.html'), encoding='utf-8').read()
    open(os.path.join(build, 'page.html'), 'w', encoding='utf-8').write(tpl.replace('__THEME__', json.dumps(th, ensure_ascii=False).replace('<', '\\u003c')))
    run(['node', os.path.join(KIT, 'render.js'), os.path.join(build, 'page.html'), build])
    run([sys.executable, '-I', os.path.join(KIT, 'audio.py'), os.path.join(build, 'son.wav'), str(idx + 3)])
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(build, 'list.txt'), '-c', 'copy', os.path.join(build, 'v.mp4')])
    tmp = os.path.join(outdir, 'video.tmp.mp4')
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(build, 'v.mp4'), '-i', os.path.join(build, 'son.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', tmp])
    os.replace(tmp, os.path.join(outdir, 'video.mp4'))
    shutil.rmtree(build, ignore_errors=True)

if '--photo' in sys.argv and '--texts-only' not in sys.argv:
    pb = os.path.join(KIT, 'build'); os.makedirs(pb, exist_ok=True)
    ptpl = open(os.path.join(KIT, 'photo.html'), encoding='utf-8').read()
    open(os.path.join(pb, 'photo.html'), 'w', encoding='utf-8').write(ptpl.replace('__THEME__', json.dumps(th, ensure_ascii=False).replace('<', '\\u003c')))
    run(['node', os.path.join(KIT, 'photo.js'), os.path.join(pb, 'photo.html'), os.path.join(outdir, 'photo.jpg')])
    shutil.rmtree(pb, ignore_errors=True)
tags = ' '.join('#' + t for t in th.get('tags', []) + ['autoservice', 'autoservicepro'])
post = {"date": day.isoformat(), "theme": th.get('id', name),
        "video_url": "https://raw.githubusercontent.com/elbenzarti000-web/auto-service-media/main/media/%s/video.mp4" % name,
        "photo_url": "https://raw.githubusercontent.com/elbenzarti000-web/auto-service-media/main/media/%s/photo.jpg" % name,
        "caption": th['caption'] + ' Télécharge Auto Service PRO, lien dans la bio. Abonne-toi pour une astuce auto chaque jour.\n\n' + LINKS + '\n\n' + tags,
        "youtube_title": (th['title'] + ' #shorts')[:100],
        "youtube_description": th['caption'] + ' Abonne-toi pour une astuce auto chaque jour.\n\nAuto Service PRO : votre voiture entre de bonnes mains !\n\n' + LINKS + '\n\n' + tags,
        "x_text": th['x'] + '\n\niPhone : ' + APPLE + '\nAndroid : ' + PLAY + '\n#AutoService'}
json.dump(post, open(os.path.join(outdir, 'post.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(json.dumps(post, ensure_ascii=False, indent=2))
