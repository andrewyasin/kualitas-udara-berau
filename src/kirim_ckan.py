"""Perbarui resource di Portal Satu Data Berau (CKAN). Dilewati bila rahasia belum diisi.
Env: CKAN_API_KEY, CKAN_RES_KAMPUNG, CKAN_RES_KECAMATAN, CKAN_RES_KABUPATEN"""
import json, os, urllib.request, uuid
from ambil_data import ROOT

URL = "https://data.beraukab.go.id"

class TanpaAlih(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None

def kirim(res_id, path, kunci):
    batas = uuid.uuid4().hex
    isi = (f'--{batas}\r\nContent-Disposition: form-data; name="id"\r\n\r\n{res_id}\r\n'
           f'--{batas}\r\nContent-Disposition: form-data; name="upload"; filename="{path.name}"\r\n'
           'Content-Type: text/csv\r\n\r\n').encode() + path.read_bytes() + f"\r\n--{batas}--\r\n".encode()
    req = urllib.request.Request(f"{URL}/api/3/action/resource_patch", data=isi, headers={
        "Authorization": kunci, "Content-Type": f"multipart/form-data; boundary={batas}"})
    with urllib.request.build_opener(TanpaAlih).open(req, timeout=60) as r:
        if not json.load(r).get("success"):
            raise RuntimeError("CKAN menolak pembaruan " + path.name)

if __name__ == "__main__":
    kunci = os.getenv("CKAN_API_KEY")
    if not kunci:
        print("CKAN_API_KEY kosong; lewati.")
    else:
        for env, nama in [("CKAN_RES_KAMPUNG", "kampung_kelurahan"), ("CKAN_RES_KECAMATAN", "kecamatan"), ("CKAN_RES_KABUPATEN", "kabupaten"), ("CKAN_RES_PRAKIRAAN", "prakiraan")]:
            if os.getenv(env):
                kirim(os.getenv(env), ROOT / f"data/terkini/{nama}.csv", kunci)
                print("Terkirim:", nama)
