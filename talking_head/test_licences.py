"""Supacharge is a paid school: no step here may load a model that is not for business use.
  python3 -m unittest discover -s talking_head -p 'test_*.py'
What each was and why it went: README.md, "Engines and their licences"."""
import os, re, unittest
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
BARRED = re.compile(r'buffalo|MMS_FA|gfpgan|79999_iter|face-parse-bisent|codeformer|insightface', re.I)
CLEARS_AWAY = 'rm -rf "$LP_SRC/src/utils/dependencies/insightface"'      # setup.sh takes it out


def code_only(path):
    s = Path(path).read_text(encoding='utf-8')
    if path.endswith('.py'):
        s = re.sub(r'""".*?"""', '', s, flags=re.S)
    return [l for l in (re.sub(r'(^|\s)#.*', '', l) for l in s.splitlines()) if l.strip() and CLEARS_AWAY not in l]


class Licences(unittest.TestCase):
    def test_no_barred_model_is_loaded(self):
        files = [os.path.join(HERE, f) for f in sorted(os.listdir(HERE)) if f.endswith(('.py', '.sh', '.txt')) and f != os.path.basename(__file__)]
        files.append(os.path.join(HERE, '../.github/workflows/face_pack.yml'))
        bad = [f'{os.path.basename(f)}: {l.strip()}' for f in files for l in code_only(f) if BARRED.search(l)]
        self.assertEqual(bad, [])

    def test_the_finder_replaces_insightface_everywhere(self):
        setup = Path(HERE, 'setup.sh').read_text(encoding='utf-8')
        self.assertIn('face_finder.py" "$LP_SRC/src/utils/face_analysis_diy.py"', setup)
        self.assertIn(CLEARS_AWAY, setup)

    def test_only_named_files_of_ditto_are_fetched(self):
        # Its weights page also holds an InsightFace detector.
        setup = Path(HERE, 'setup.sh').read_text(encoding='utf-8')
        fetched = re.search(r"d\('digital-avatar/ditto-talkinghead'.*?allow_patterns=\[(.*?)\]", setup, re.S).group(1)
        self.assertEqual(sorted(re.findall(r"'([^']+)'", fetched)), [
            'ditto_cfg/v0.4_hubert_cfg_pytorch.pkl', 'ditto_pytorch/aux_models/hubert_streaming_fix_kv.onnx',
            'ditto_pytorch/models/lmdm_v0.4_hubert.pth'])

    def test_a_new_set_says_what_it_was_drawn_with(self):
        # The server gives out no set without it (agent lms/pulsar/lib/voice_rules.py, FACE_MARK).
        self.assertIn("os.path.join(set_dir, 'made_with.json')", '\n'.join(code_only(os.path.join(HERE, 'face_set.py'))))


if __name__ == '__main__':
    unittest.main()
