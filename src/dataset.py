import os

import requests
import webbrowser
import xml.etree.ElementTree as ET

from math import log2, log10, floor
from datetime import datetime as dt

class Dataset:

    def b_to_any(self, n):
        suffixes2 = {10: "KiB", 20: "MiB", 30: "GiB"}

        # If n can already be represented in bytes, return itself
        if n < 1024:
            return n, "B"

        power = 10 * floor(log2(n) / 10)
        size = n / pow(2, power)
        return size, suffixes2[power]

    def download_dataset(self):
        today = dt.now()
        year, month = today.year, today.month
        date = f"{year}{month}01"

        headers = {"User-Agent": "Isologia/0.0 (https://github.com/clairebearz32bit/isologia)"}
        uri = f"https://dumps.wikimedia.org"

        status = requests.get(uri + f"/enwiktionary/{date}/dumpstatus.json", headers=headers)

        # check if the request succeeds
        if status.status_code != 200:
            raise FileNotFoundError("could not find dump status")

        # TODO Add feature to use partial files by changing articlesmultistreamdumprecombine to articlesmultistreamdump
        info = status.json()["jobs"]["articlesmultistreamdumprecombine"]["files"][f"enwiktionary-{date}-pages-articles-multistream.xml.bz2"]
        size = int(info["size"])
        size = self.b_to_any(size)
        download_url = info["url"]
        sha1 = info["sha1"]
        md5 =  info["md5"]

        verify_downlaod = input(f"Warning: this file will be: {size[0]:.2f} {size[1]} uncompressed, are you sure? (y/n):\n")

        if verify_downlaod.lower() != "y":
            raise Exception("Download aborted")

        download_url = uri + download_url
        webbrowser.open(download_url)

    def get_word(self, word, dataset_path):
        if not os.path.exists(os.path.abspath(dataset_path)):
            raise FileNotFoundError(dataset_path)

        tree = ET.iterparse(dataset_path)
        # tree = ET.iterparse("../datasets/DUMMYDATA.xml")
        ns = "{http://www.mediawiki.org/xml/export-0.11/}"

        for event, elem in tree:
            if elem.tag == ns + "page":
                title = elem.findtext(ns + "title")

                if word == title:
                    text = elem.findtext(f"{ns}revision/{ns}text")
                    return text
                    # print(text)

        # for i, child in enumerate(root):
        #     if child.tag.endswith("page"):
        #         print(child[0].text) 
        #
        #     if i == 100:
        #         break

