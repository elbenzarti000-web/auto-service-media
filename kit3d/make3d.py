# Fabrique la vidéo 3D du jour : rendu des plans, musique, voix off calée plan par plan, post.json.
# Usage (depuis la racine du dépôt) : python3 -I kit3d/make3d.py JOUR --script sujet.json [--voice voix.mp3] [--name dossier]
import argparse, json, os, subprocess, sys, shutil, time, wave, re
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = os.path.join(ROOT, 'kit3d')
LINKS = ("iPhone : https://apps.apple.com/fr/app/autoservicepro/id6760113642\n"
         "Android : https://play.google.com/store/apps/details?id=app.emergent.proadminbuild0d6c5d7e\n"
         "Site : https://pro-admin-build.emergent.host/")

def run(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)

def music(path, shots, seed):
    sr = 44100; D = sum(s['dur'] for s in shots); n = int(sr * D); out = np.zeros(n); rng = np.random.default_rng(seed)
    def add(sig, at):
        i = int(at * sr); j = min(n, i + len(sig)); out[i:j] += sig[:j - i]
    def env(L, a=.005, r=.1):
        x = np.arange(int(L * sr)) / sr; return x, np.minimum(1, x / a) * np.exp(-x / r)
    out += np.convolve(rng.standard_normal(n), np.ones(6) / 6, 'same') * .03
    x = np.arange(n) / sr; out += np.sin(2 * np.pi * 41 * x) * .06 * (1 + np.sin(2 * np.pi * .5 * x)) / 2
    b = 60 / (92 + seed % 4 * 6); first = shots[0]['dur']
    roots = [[55, 55, 65.4, 73.4], [49, 49, 58.3, 65.4], [61.7, 61.7, 73.4, 82.4]][seed % 3]
    i = 0
    while first + i * b < D - 1.5:
        tt = first + i * b
        x, e = env(.4, .002, .14); add(np.sin(2 * np.pi * (48 + 80 * np.exp(-x * 30)) * x) * e * .7, tt)
        if i % 2: x, e = env(.08, .001, .02); add(rng.standard_normal(len(x)) * e * .12, tt)
        f = roots[i % 4]; x, e = env(b * .9, .01, .25); add((np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * e * .25, tt)
        i += 1
    acc = 0
    for s in shots[:-1]:
        acc += s['dur']; L = .6; x = np.arange(int(L * sr)) / sr
        add(np.convolve(rng.standard_normal(len(x)), np.ones(10) / 10, 'same') * np.sin(np.pi * x / L) ** 2 * .4, acc - .35)
    for k, fq in enumerate([392, 523.3, 659.3, 784]):
        x, e = env(3, .005, 1.0); add((np.sin(2 * np.pi * fq * x) + .2 * np.sin(4 * np.pi * fq * x)) * e * .18, D - 2.6 + k * .12)
    out[:int(.3 * sr)] *= np.linspace(0, 1, int(.3 * sr)); out[-int(.8 * sr):] *= np.linspace(1, 0, int(.8 * sr))
    out = out / np.max(np.abs(out)) * .89; s16 = (out * 32767).astype(np.int16)
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.column_stack([s16, s16]).ravel().tobytes()); w.close()

def duration(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode().strip())

def voice_cuts(voice, shots):
    """Coupe la voix aux pauses les plus proches de la part de texte de chaque plan."""
    D = duration(voice)
    log = subprocess.run(['ffmpeg', '-i', voice, '-af', 'silencedetect=noise=-35dB:d=0.25', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
    mids = [((a + b) / 2, b - a) for a, b in zip(st, en) if 0.2 < (a + b) / 2 < D - 0.2]
    lines = [s.get('voice', '') for s in shots]; tot = sum(len(l) for l in lines) or 1
    cuts, acc, prev = [0.0], 0, 0.0
    for k in range(len(lines) - 1):
        acc += len(lines[k])
        if not lines[k + 1]: cuts.append(cuts[-1]); continue
        target = D * acc / tot; cand = [m for m in mids if m[0] > prev + 0.3]
        # les longues pauses sont les fins de phrase : elles l'emportent sur une petite pause un peu plus proche
        c = min(cand, key=lambda m: abs(m[0] - target) - m[1])[0] if cand else target
        cuts.append(c); prev = c
    cuts.append(D)
    return [(cuts[i], cuts[i + 1]) for i in range(len(lines))]

def subs_ass(path, placed):
    """Sous-titres façon TikTok : la phrase dite, par paquets de 2 à 4 mots, calés dans la durée de chaque segment de voix."""
    def ts(t):
        t = max(0, t); return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
    ev = []
    for at, dur, text in placed:
        words = []
        for w in text.replace('\n', ' ').split():  # « route ? » : la ponctuation française isolée reste avec son mot
            if words and w in '?!:;»': words[-1] += '\u00a0' + w
            else: words.append(w)
        sents, cur = [], []
        for w in words:
            cur.append(w)
            if w[-1] in '.?!:,': sents.append(cur); cur = []
        if cur: sents.append(cur)
        chunks = []
        for se in sents:  # paquets équilibrés de 3 mots au plus, pour ne pas laisser un mot seul
            k = -(-len(se) // 3); base, extra = divmod(len(se), k); i = 0
            for j in range(k):
                n = base + (1 if j < extra else 0); chunks.append(' '.join(se[i:i + n])); i += n
        tot = sum(len(c) for c in chunks) or 1; t = at
        for c in chunks:
            d = dur * len(c) / tot
            ev.append(f'Dialogue: 0,{ts(t)},{ts(t + d)},S,,0,0,0,,{c.replace("{", "(").replace("}", ")")}'); t += d
    head = ('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\n'
            'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n'
            'Style: S,Inter,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,2,2,80,80,760,1\n\n'
            '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n')
    open(path, 'w').write(head + '\n'.join(ev) + '\n')

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('jour'); ap.add_argument('--script', required=True)
    ap.add_argument('--voice'); ap.add_argument('--name')
    ap.add_argument('--voix-perso', action='append', default=[], metavar='NOM=FICHIER', help='sketch : une voix par personnage (speaker des plans), ex. conducteur=a.mp3')
    ap.add_argument('--soustitres', action='store_true', help='graver les sous-titres de la voix (désactivé par défaut, choix de BenX du 19/12)'); a = ap.parse_args()
    sc = json.load(open(a.script)); shots = sc['shots']
    assert shots and all(s.get('dur', 0) > 0 for s in shots), 'chaque plan doit avoir une durée'
    name = a.name or a.jour; dest = os.path.join(ROOT, 'media', name); os.makedirs(dest, exist_ok=True)
    build = os.path.join(ROOT, 'kit3d', 'build', name); os.makedirs(build, exist_ok=True)
    if not os.path.isdir(os.path.join(K, 'node_modules', 'three')):
        run(['npm', 'install', '--silent', '--no-audit', '--no-fund'], cwd=K)
    old = os.path.join(build, 'script.json'); silent = os.path.join(build, 'muet.mp4')
    same = os.path.exists(old) and os.path.exists(silent) and os.path.getmtime(silent) > os.path.getmtime(os.path.join(K, 'engine.html'))
    voices = {'_': a.voice} if a.voice else {}
    for v in a.voix_perso: n, f = v.split('=', 1); voices[n] = f
    who = lambda s: (s.get('speaker') or '_') if a.voix_perso else '_'
    placed = []  # (plan, voix, début dans la vidéo, début et fin dans le fichier)
    if voices:
        segs = [None] * len(shots)
        for nm, f in voices.items():
            idx = [i for i, s in enumerate(shots) if who(s) == nm]
            if idx:
                # « cut » dans le plan : bornes exactes de la voix (mots horodatés), sinon coupe aux pauses
                for i, cut in zip(idx, voice_cuts(f, [shots[i] for i in idx])): segs[i] = (nm, *shots[i].get('cut', cut))
        missing = [i for i, s in enumerate(shots) if s.get('voice') and segs[i] is None]
        assert not missing, f'pas de voix pour les plans {missing} (speaker sans --voix-perso)'
        start = 0; nxt = 0.0
        for i, sh in enumerate(shots):
            if segs[i] and segs[i][2] - segs[i][1] > 0.05:
                at = max(start + 0.1, nxt); placed.append((i, segs[i][0], at, segs[i][1], segs[i][2])); nxt = at + (segs[i][2] - segs[i][1]) + 0.1
                sh['talk'] = [round(at, 3), round(segs[i][2] - segs[i][1], 3)]
            start += sh['dur']
    json.dump(sc, open(os.path.join(build, 'script.new.json'), 'w'), ensure_ascii=False)
    same = same and open(old).read() == open(os.path.join(build, 'script.new.json')).read()
    os.replace(os.path.join(build, 'script.new.json'), old)
    rel = os.path.relpath(os.path.join(build, 'script.json'), ROOT)
    port = '8766'; srv = subprocess.Popen([sys.executable, '-m', 'http.server', port, '-d', ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1)
        if not same:  # même script déjà filmé : on garde l'image (utile pour refaire seulement le son)
          run(['node', os.path.join(K, 'render3d.js'), rel, silent], env=dict(os.environ, PORT=port), cwd=K)
    finally:
        srv.terminate()
    D = sum(s['dur'] for s in shots); mus = os.path.join(build, 'musique.wav'); music(mus, shots, sum(map(ord, sc.get('id', name))) % 97)
    out = os.path.join(dest, 'video.mp4')
    if voices:
        names = list(voices); f = []; lab = []; txt = []
        for i, nm, at, s0, s1 in placed:
            ms = int(at * 1000); f.append(f'[{1 + names.index(nm)}:a]atrim={s0:.3f}:{s1:.3f},asetpts=PTS-STARTPTS,adelay={ms}|{ms}[v{i}]'); lab.append(f'[v{i}]')
            if shots[i].get('voice'): txt.append((at, s1 - s0, shots[i]['voice']))
        nxt = max((at + s1 - s0 for _, _, at, s0, s1 in placed), default=0)
        if nxt > D + 0.2: print(f'attention : la voix déborde de {nxt - D:.1f} s, raccourcis le texte', file=sys.stderr)
        mi = 1 + len(names)
        f.append(''.join(lab) + f'amix=inputs={len(lab)}:normalize=0,volume=1.6,apad=whole_dur={D}[voice]')
        f.append(f'[{mi}:a]lowpass=f=900,lowpass=f=900,volume=0.5[bg]'); f.append('[bg][voice]amix=inputs=2:normalize=0:duration=first,volume=6dB,alimiter=limit=0.95[a]')
        if a.soustitres: ass = os.path.join(build, 'soustitres.ass'); subs_ass(ass, txt); f.append(f"[0:v]ass={ass}[vo]")
        else: f.append('[0:v]null[vo]')
        run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, *sum([['-i', voices[n]] for n in names], []), '-i', mus, '-filter_complex', ';'.join(f), '-map', '[vo]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '256k', '-t', str(D), out + '.tmp.mp4'])
    else:
        run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', mus, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-af', 'lowpass=f=900,lowpass=f=900,volume=3dB,alimiter=limit=0.95', '-c:a', 'aac', '-b:a', '192k', '-t', str(D), out + '.tmp.mp4'])
    os.replace(out + '.tmp.mp4', out)
    tags = ' '.join('#' + t.lstrip('#') for t in sc.get('tags', [])) + ' #autoservice #autoservicepro'
    cap = sc.get('caption', '').strip()
    post = {'date': a.jour, 'theme': sc.get('id', name), 'format': '3d' + ('-sketch' if a.voix_perso else '-voix' if voices else ''),
            'video_url': f'https://raw.githubusercontent.com/elbenzarti000-web/auto-service-media/main/media/{name}/video.mp4',
            'caption': f'{cap}\n\nAbonne-toi pour une astuce auto chaque jour.\n\n{LINKS}\n\n{tags}', 'youtube_title': sc.get('title', '')[:75] + ' #shorts',
            'youtube_description': f'{cap} Abonne-toi pour une astuce auto chaque jour.\n\nAuto Service PRO : votre voiture entre de bonnes mains !\n\n{LINKS}\n\n{tags}',
            'x_text': sc.get('x', '')[:170] + "\n\niPhone : https://apps.apple.com/fr/app/autoservicepro/id6760113642\nAndroid : https://play.google.com/store/apps/details?id=app.emergent.proadminbuild0d6c5d7e\n#AutoService"}
    json.dump(post, open(os.path.join(dest, 'post.json'), 'w'), ensure_ascii=False, indent=2)
    print(out, f'{D:.1f} s')

if __name__ == '__main__':
    main()
