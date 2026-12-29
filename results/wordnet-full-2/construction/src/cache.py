from pathlib import Path
import msgpack
class Corpus:
    """Map immutable source records into compact per-synset payloads."""
    def __init__(self,cache):
        self.rows={}
        with (cache/'records.bin').open('rb') as f:
            for sid,r in msgpack.Unpacker(f,raw=False):
                self.rows[sid]=msgpack.packb(r,use_bin_type=True)
    def __len__(self):return len(self.rows)
    def __getitem__(self,sid):return msgpack.unpackb(self.rows[sid],raw=False)
