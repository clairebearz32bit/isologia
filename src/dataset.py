import xml.etree.ElementTree as ET
import os


class Dataset:
    def find_word(self, word):

        tree = ET.iterparse("../datasets/enwiktionary-20261101-pages-articles-multistream1.xml")
        # tree = ET.iterparse("../datasets/DUMMYDATA.xml")
        ns = "{http://www.mediawiki.org/xml/export-0.11/}"

        for event, elem in tree:
            if elem.tag == ns + "page":
                title = elem.findtext(ns + "title")

                if word == title:
                    text = elem.findtext(f"{ns}revision/{ns}text")
                    print(text)

        # for i, child in enumerate(root):
        #     if child.tag.endswith("page"):
        #         print(child[0].text) 
        #
        #     if i == 100:
        #         break


if __name__ == '__main__':
    dataset = Dataset()
    dataset.find_word("enchanting")