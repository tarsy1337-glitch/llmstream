from pathlib import Path

symbols = " .\n?,!@#№$%^&*()"

def get_fragments(dir_path):
    fragments = []
    path = Path(dir_path)
    counter = 1

    for file in path.glob("*.md"):
        with open(file.absolute(), "r") as file:
            file_content = file.read()

        chunks = file_content.split("##")
        for chunk in chunks:
            fragments.append(
                {
                    "id": counter,
                    "file_name": file.name,
                    "title": chunk.split("\n")[0],
                    "text": chunk
                }
            )
            counter += 1

    return fragments

def search_fragments(query, fragments):
    words = [word.lower().strip(symbols) for word in query.split(" ")]

    # вариант 2
    # additional_words = []
    # for word in words:
    #     while len(word) > 4:
    #         new_word = word[:-1]
    #         additional_words.append(new_word)
    #         word = new_word

    # words.extend(additional_words)

    hits = {}

    for fragment in fragments:
        for word in words:

            # вариант 1
            while len(word) >= 4:
                if word in fragment["text"].lower():
                    hits[fragment["id"]] = fragment
                    break

                word = word[:-1]

            # вариант 2
            # if word not in fragment["text"].lower():
            #     continue  
            # if fragment["id"] not in hits:
            #     hits[fragment["id"]] = fragment

    return list(hits.values())