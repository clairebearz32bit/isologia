from src.word import Word

if __name__ == '__main__':
    word = Word("idiosyncratic")
    r = word.get_etymology()
    print(r)

    for node in word.parse_etymology():
        print(node)

