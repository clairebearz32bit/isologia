import xml.etree.ElementTree as ET
import os
import time


class Dataset:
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


if __name__ == '__main__':
    start = time.time()
    path = r"../datasets/enwiktionary-20261101-pages-articles-multistream.xml"
    dataset = Dataset()
    dataset.get_word("enchanting", path)
    end = time.time()
    print(end - start)