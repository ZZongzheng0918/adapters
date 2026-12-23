"""Replay trusted RoboRefer, Harbor and archived inputs. No model or network access."""
import argparse, contextlib, csv, hashlib, io, json, math, os, runpy, struct, tempfile, zlib
from pathlib import Path
from PIL import Image

HASHES = {
    'r1': '4cca51cb9c705b618d32689ac71258d4a1e40ad5774dc80540c955701983b1e9',
    'r2': '15e6a221b47688d7bb3eb9fd0220c0a77adbf0131822b6d5189dd4baf4acd17e',
    'r3': 'fccf763dd4abe17c324e5cdbac0e4ee6442c3567768b9058125486c4989619d2'
}
def audit(upstream, tasks, archive):
    code = runpy.run_path(str(upstream / 'Evaluation/summarize_acc.py'))
    scorer = tasks / 'refspatial-bench-location-003/tests/grade.py'
    assert hashlib.sha256(scorer.read_bytes().replace(b'\r\n',b'\n')).hexdigest() == 'fc487d7e51170aa2e259061621f5260fb7cdb2b4a21f463b9a2f54cf74baf8a2'
    grade = runpy.run_path(str(scorer))['score']
    output = io.StringIO()
    w = csv.writer(output, lineterminator='\n')
    w.writerow(['round','side','task','upstream_skipped','upstream_score','harbor_score','archived_score'])
    def compare(task, text):
        raw = (tasks / task / 'tests/target.bin').read_bytes()
        width,height = struct.unpack('>II',raw[:8])
        mask = zlib.decompress(raw[8:])
        assert len(mask)==width*height and max(mask)==1
        image = Path('RefSpatial-Bench') / 'check' / (task+'.png')
        if not image.exists():
            Image.frombytes('L',(width,height),mask).point([0]+[255]*255).save(str(image))
        data = [{'question_id':task,'text':text,'mask_path':image.name}]
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            code['compute_accuracy'](data,'check',code['text2pts'])
        return data[0].get('accuracy'),grade(text,width,height,mask)
    Path('RefSpatial-Bench/check').mkdir(parents=True)
    sample=None
    for label, digest in HASHES.items():
        content = (archive / (label+'.json')).read_bytes()
        assert hashlib.sha256(content).hexdigest()==digest
        rows = json.loads(content)['trials']
        ids = {r['id'] for r in rows}
        assert len(ids)==len(rows)==20 and (sample is None or ids==sample)
        sample=ids
        for row in rows:
            for side in ('original','harbor'):
                a = row[side]
                x,y = compare(row['id'],a['text'])
                w.writerow([label,side,row['id'],int(x is None),x,y,a['score']])
                assert x is not None, (label,side,row['id'],'missing upstream accuracy')
                assert math.isclose(x,y,abs_tol=1e-12) and math.isclose(y,a['score'],abs_tol=1e-12)
    for label,text in [('reversed-x','(0.8, 0.1, 0.2, 0.4)'),('reversed-y','(0.1, 0.8, 0.4, 0.2)'),('empty','')]:
        name='refspatial-bench-location-003'
        x,y=compare(name,text)
        assert y==0 and (x==0 if label=='empty' else x is None)
        w.writerow(['synthetic',label,name,int(x is None),x,y,''])
    return output.getvalue().encode('utf-8')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions must be enabled')
    ap=argparse.ArgumentParser(description=__doc__)
    for key in ['roborefer','tasks','archive']:
        ap.add_argument(key,type=lambda p:Path(p).resolve())
    args=ap.parse_args()
    cwd=Path.cwd()
    with tempfile.TemporaryDirectory() as tmp:
        try:
            os.chdir(tmp)
            data=audit(args.roborefer,args.tasks,args.archive)
        finally:
            os.chdir(cwd)
    report=Path('parser-audit.csv')
    if report.exists():assert report.read_bytes()==data
    else:report.write_bytes(data)
    print('120 archived responses, no skipped rows, all scores agree. Three synthetic controls passed.')
