import spacy
import networkx as nx   
import time

import spacy.tokens

import asyncio
import aiohttp
from collections import OrderedDict
from itertools import combinations
from dataclasses import dataclass
from auto_admin_bot.tg_parser import TgParser
from auto_admin_bot.additional_types import TGPost
from auto_admin_bot.additional_exceptions import NoNewsException
# communities = nx.algorithms.community.louvain_communities(G)
# new_posts = [i for i in new_posts if i.text != "Channel created" and i.text is not None]

""" Алгоритм
Как и прежде, добавлять все статьи в граф и строить веса между узлами по коэффициенту подобия 
Выделять сообщества и из этих сообществ выбирать самую свежую статью
Самые свежие статьи из сообществ и статьи-одиночки добавлять в список, который затем отправляется нейросети
"""

@dataclass
class NodeData:
    post: TGPost
    is_written: bool
    nlp_vector: spacy.tokens.Doc

nlp = spacy.load('ru_core_news_md')

def similarity_coefficient(doc1, doc2):
    similarity = doc1.similarity(doc2)
    return similarity

def get_posts(new_posts: list[TGPost], last_written_posts: list[TGPost]):
    # Эта функция строит ненаправленный граф, в котором вершины - это текст статей.
    # Ребра - это коэффициент подобия текстов статей
    if not new_posts:
        raise NoNewsException()   

    all_nodes = []
    last_written_posts_ids = set()
    for id, post in enumerate(new_posts):
        node = (id, NodeData(post=post, is_written=False, nlp_vector=nlp(post.text)).__dict__)
        all_nodes.append(node)

    for id, post in enumerate(last_written_posts, start=len(new_posts)):
        node = (id, NodeData(post=post, is_written=True, nlp_vector=nlp(post.text)).__dict__)
        all_nodes.append(node) 
        last_written_posts_ids.add(id)
            

    G = nx.Graph()
    G.add_nodes_from(all_nodes)

    # for i in range(len(all_nodes)):
    #     print(i, G.nodes[i])


    for i, j in combinations(range(len(all_nodes)), 2):
            vec1 = all_nodes[i][1]["nlp_vector"]
            vec2 = all_nodes[j][1]["nlp_vector"]
            weight = vec1.similarity(vec2)
            G.add_edge(i, j, weight=weight)



    communities = nx.algorithms.community.louvain_communities(G)
    chosen_posts = []
    for community in communities:
        if not last_written_posts_ids & community:
            chosen_posts.append(sorted([G.nodes[i] for i in community], key=lambda i: i["post"].date)[-1])
            

async def main():
    async with aiohttp.client.ClientSession() as session:
        texts1: OrderedDict = await TgParser().get_new_posts("test_channel_for_bot14", "24")
        texts2 = await TgParser().get_new_posts("t3st_chnnl", "2")

    print(get_posts(texts1 + texts2))

if __name__ == "__main__":
    asyncio.run(main())


