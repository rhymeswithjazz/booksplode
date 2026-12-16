import re
import sys
import uuid
import xml.etree.ElementTree as ET

SITE = "https://rhymeswithjazz.github.io/booksplode/"
FEED = SITE + "feed.xml"
COVER = SITE + "cover.jpg"
TITLE = "iFanboy Booksplode"
DESCRIPTION = (
    "The iFanboy crew digs into a comic or graphic novel in each Booksplode. "
    "An unofficial feed of the original iFanboy episodes."
)
PODCAST_NAMESPACE = uuid.UUID("ead4c236-bf58-58c6-a2c6-a6b28d128cb6")
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "content": "http://purl.org/rss/1.0/modules/content/",
    "itunes": "http://www.itunes.com/dtds/podcast-1.0.dtd",
    "podcast": "https://podcastindex.org/namespace/1.0",
}
for prefix, uri in NS.items():
    ET.register_namespace(prefix, uri)


def tag(prefix, name):
    return f"{{{NS[prefix]}}}{name}"


def build_feed(source):
    # Start fresh because the source contains a redirect back to the main show.
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = TITLE
    ET.SubElement(channel, "link").text = SITE
    ET.SubElement(channel, "description").text = DESCRIPTION
    ET.SubElement(channel, tag("atom", "link"), rel="self", href=FEED, type="application/rss+xml")
    show_id = uuid.uuid5(PODCAST_NAMESPACE, FEED.removeprefix("https://"))
    ET.SubElement(channel, tag("podcast", "guid")).text = str(show_id)
    ET.SubElement(channel, tag("itunes", "image"), href=COVER)
    ET.SubElement(channel, tag("itunes", "type")).text = "episodic"
    image = ET.SubElement(channel, "image")
    ET.SubElement(image, "url").text = COVER
    ET.SubElement(image, "title").text = TITLE
    ET.SubElement(image, "link").text = SITE
    for field in ("language", "copyright", "itunes:author", "itunes:explicit", "itunes:category"):
        channel.extend(source.findall(field, NS))

    numbers = set()
    for item in source.findall("item"):
        title = item.findtext("title", "")
        if "booksplode" not in title.casefold():
            continue
        audio = item.find("enclosure")
        if not item.findtext("guid") or audio is None or not audio.get("url"):
            raise ValueError(f"Missing episode ID or audio for {title}")

        # The main show uses its own numbering and calls #67 simply "Legends".
        for field in (
            "itunes:title", "itunes:episode", "itunes:season", "itunes:image",
            "podcast:episode", "podcast:season",
        ):
            for node in item.findall(field, NS):
                item.remove(node)
        if match := re.search(r"Booksplode\s*#(\d+)", title, re.I):
            number = int(match[1])
            numbers.add(number)
            ET.SubElement(item, tag("itunes", "episode")).text = str(number)
        channel.append(item)

    # A truncated upstream feed must not replace the archive on Pages.
    missing = set(range(1, 85)) - numbers
    if missing:
        raise ValueError(f"Missing Booksplode episodes: {sorted(missing)}")
    return ET.ElementTree(rss)


if __name__ == "__main__":
    source = ET.parse(sys.stdin.buffer).find("channel")
    feed = build_feed(source)
    feed.write(sys.stdout.buffer, encoding="utf-8", xml_declaration=True)
