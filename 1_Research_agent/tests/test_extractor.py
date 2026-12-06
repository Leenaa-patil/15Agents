
from tools.extractor import extract_article


def main():

    url = "https://www.ibm.com/think/topics/graphrag"

    print("Fetching webpage...\n")

    content = extract_article(url)

    if content:

        print("ARTICLE CONTENT:\n")

        print(content[:3000])

        print("\nTOTAL CHARACTERS:", len(content))

    else:

        print("Could not extract article.")


if __name__ == "__main__":
    main()
