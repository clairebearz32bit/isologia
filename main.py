import time
from threading import Thread

from src.word import Word

if __name__ == '__main__':
    path = r"datasets/enwiktionary-20261101-pages-articles-multistream.xml"
    word = input("Enger a word:\n")
    word = Word(word, path)
    r = word.get_etymology("datasets/enwiktionary-20261101-pages-articles-multistream.xml")
    print(r)
    #
    # for node in word.parse_etymology():
    #     print(node)

