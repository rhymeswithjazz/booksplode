# iFanboy Booksplode

Follow [the Booksplode feed](https://rhymeswithjazz.github.io/booksplode/feed.xml) by URL in your podcast app.

This unofficial feed keeps episodes with "Booksplode" anywhere in the title of [iFanboy's podcast](https://feeds.captivate.fm/ifanboy/). Each episode keeps its original audio link, ID, date and notes. Booksplode has its own cover, show ID and episode numbers.

GitHub Actions checks the source daily at 06:23 UTC and publishes the feed to GitHub Pages. If any of episodes 1 through 84 disappear, the build fails and the last published feed stays live.

To refresh it now, open [Publish Booksplode](https://github.com/rhymeswithjazz/booksplode/actions/workflows/publish.yml) and choose **Run workflow**. If GitHub [pauses the schedule after 60 days of inactivity](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows), choose **Enable workflow** first.

To build a local copy with Python 3.9 or later, run

```sh
curl -fsSL https://feeds.captivate.fm/ifanboy/ | python3 booksplode.py > feed.xml
```
