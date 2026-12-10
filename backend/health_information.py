import requests
from bs4 import BeautifulSoup


HEALTH_TOPICS = {
    "diabetes": "https://www.who.int/news-room/fact-sheets/detail/diabetes",
    "dengue": "https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue",
    "malaria": "https://www.who.int/news-room/fact-sheets/detail/malaria",
    "tuberculosis": "https://www.who.int/news-room/fact-sheets/detail/tuberculosis",
    "physical_activity": "https://www.who.int/news-room/fact-sheets/detail/physical-activity",
    "healthy_diet": "https://www.who.int/news-room/fact-sheets/detail/healthy-diet"
}


def get_health_information(topic):

    if topic not in HEALTH_TOPICS:
        return {
            "title": "Topic not available",
            "paragraphs": [],
            "source": ""
        }

    url = HEALTH_TOPICS[topic]

    try:
        response = requests.get(
            url,
            timeout=15,
            headers={"User-Agent": "MediCoreAI-StudentProject/1.0"}
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        heading = soup.find("h1")
        title = heading.get_text(strip=True) if heading else topic.replace("_", " ").title()

        paragraphs = []

        for paragraph in soup.find_all("p"):
            text = paragraph.get_text(" ", strip=True)

            if len(text) > 50:
                paragraphs.append(text)

            if len(paragraphs) >= 8:
                break
            if not paragraphs:
                paragraphs.append(
                "No health information could be extracted from the source. Please visit the WHO website."
            )

        return {
            "title": title,
            "paragraphs": paragraphs,
            "source": url
        }

    except requests.RequestException:
        return {
            "title": "Information temporarily unavailable",
            "paragraphs": [
                "The health information could not be retrieved. Please check your internet connection or try again later."
            ],
            "source": url
        }