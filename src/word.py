from __future__ import annotations

import re
import json
import requests
import warnings
import networkx as nx

from enum import Enum
from .dataset import Dataset
from dataclasses import dataclass, field


"""
General algorithm flow:
1. Get etymology off of wiktionary using requests and find the etymology using regex:
I don't love relying on an API for this, it'd be nice to find a dataset. Would require something like pandas to parse the data.

2. Clean the data and use a generator function to yield the results.

3. Get different word etymology types:
I don't think this is the best way to do this. It'd be better if I could find static sources for categorization.
Wiktionary appears to have dozens of templates for etymologies, so it is difficult to choose which to include here.
inh is inherited, der is derived, surf is surface analysis, af is affix, suf is suffix, pre is prefix, m is mentioned.

4. 
"""


class Word:

    def __init__(self, word, dataset_path=None, use_local_data=True):
        self.word = word

        if dataset_path is None:
            raise RuntimeError("You must specify a dataset path or set use_local_data=True")

        self.dataset_path = dataset_path

        if not use_local_data:
            warnings.warn("This uses the Wiktionary API")

        self.use_local_data = use_local_data



    """
    WARNING: This function uses API calls to wiktionary, use it sparingly.
    Parse the JSON response and dump it into a file by default. Prepares the etymology to be put into a directed 
    multigraph with networkx. Keeping it limited to English for now, can probably extend once i add every etymological 
    template for a child.
    """
    def get_etymology(self, dump_json=False):
        if not self.use_local_data:
            URL = "https://en.wiktionary.org/w/api.php?action=parse&page={}&prop=wikitext&format=json&origin=*"
            headers = {"User-Agent": "Isologia/0.0 (https://github.com/clairebearz32bit/isologia)"}

            data = requests.get(URL.format(self.word), headers=headers).json()
            data = data["parse"]["wikitext"]["*"]

        else:
            dataset = Dataset()
            data = dataset.get_word(self.word, self.dataset_path)

        if "===Etymology===" not in data or "==English==" not in data:
            # Maybe add another source here as a fallback?
            # Can maybe add support for other languages later
            raise Exception("This word does not have an English etymology section on Wiktionary.")

        match = re.search(
            r"^==English==\s*\n.*?"
            r"^===Etymology===\s*\n"
            r"(?P<etymology>.*?)"
            r"(?=^={3,6}[^=\n].*?={3,6}\s*$|^==[^=\n].*?==\s*$|\Z)",
            data,
            flags=re.MULTILINE | re.DOTALL
        )

        if not match:
            return None

        etymology = match.group("etymology").strip()

        if dump_json == True:
            filepath = "./{}_ETYMOLOGY.json".format(self.word)

            with open(filepath, "w+") as fp:
                json.dump(etymology, fp, indent=4)

        return etymology

    def get_tokens(self):
        # TODO Incorporate Dataset() to get the word without API calls primarily. Use a boolean to determine the mode.
        # Just uses static text for now to avoid API calls while I write the logic.
        r = self.get_etymology()
        # r = """{{etymon|en|:inh|enm:ethymologie|tree=1}}\nFrom {{inh|en|enm|ethymologie}}, from {{der|en|fro|ethimologie}}, from {{der|en|la|etymologia}}, from {{der|en|grc|\u1f10\u03c4\u03c5\u03bc\u03bf\u03bb\u03bf\u03b3\u03af\u03b1}}, from {{m|grc|\u1f14\u03c4\u03c5\u03bc\u03bf\u03bd||true sense}} and {{m|grc|-\u03bb\u03bf\u03b3\u03af\u03b1||study or logic of}}, from {{m|grc|\u03bb\u03cc\u03b3\u03bf\u03c2||word; explanation}}. {{surf|en|etymo-|-logy}}."""
        r = re.split(r"[{}\n.]", r)
        for s in r:
            if s not in ("", " ", None):
                yield s

    def get_node_t(self, node):
        if "inh" in node:
            return NodeType.INHERITED

        elif "der" in node:
            return NodeType.DERIVED

        # elif

    def parse_etymology(self):
        depth = 0
        nodes = [Node(self.word, depth)]
        tokens = iter(self.get_tokens())

        for token in tokens:
            token = token.lower().split("|")
            print(token)
            parents = []
            node_t = self.get_node_t(token)
            next_token = None

            if "inh" in token:
                node_t = NodeType.INHERITED

            elif "der" in token:
                node_t = NodeType.DERIVED

            # This means this is the 1st parent
            if "tree=1" in token:
                next(tokens)

            if node_t in (NodeType.INHERITED, NodeType.DERIVED):
                token[:] = token[1:]
                word = token[-1]
                language_code = token[1]


                # print(token)

            # if "from" in token:
            #     parent = Node(token, depth)
            #     token = r[i + 1]
            #     i += 1
            #     depth -= 1
            #     nodes.append(Node(token, depth, [parent]))
            #
            # elif "and" in token:
            #     depth -= 2
            #     parent1 = Node(r[i - 1], depth)
            #     parent2 = Node(r[i + 1], depth)
            #     parents.extend([parent1, parent2])
            #
            #     token = r[i - 2]
            #     nodes.append(Node(token, depth + 1, parents))
            #
            #     i += 1

        return nodes

    def create_graph(self, word):
        G = nx.MultiDiGraph()


@dataclass
class Node:
    word: str
    depth: int
    parents: list[Node] = field(default=None)

# TODO Add all possible descendant types.. idk if an enum is best for this given how many dozens of them there are.
# &
class NodeType(Enum):
    INHERITED = 0
    DERIVED = 1
    SURFACE = 2
    PREFIX = 3
    SUFFIX = 4
    AFFIX = 5
    MENTIONED = 6