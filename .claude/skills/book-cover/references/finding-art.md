# Finding public-domain cover art

Hand-colored natural-history plates from the 18th and 19th centuries suit this layout: one animal,
drawn clearly, on plain paper. Their artists died more than 100 years ago, so the plates are in the
public domain in most countries. A faithful photograph or scan of a two-dimensional public-domain
work does not create a new copyright in the United States and in many other countries; Wikimedia
Commons marks such files "Public domain".

## Good sources

| Source | What to search | Check |
|---|---|---|
| Wikimedia Commons | the work's title, the artist, or "plate" plus the animal | The file page license says "Public domain" |
| Internet Archive | scanned books; open the full-size page image | `possible-copyright-status: NOT_IN_COPYRIGHT` |
| Biodiversity Heritage Library | the species or the book | Publication date before 1900 |

Works that have served well: Marcus Elieser Bloch, *Ichthyologie* (fish, 1785 to 1797); John Gould,
*The Birds of Europe* (1832 to 1837) and *A Monograph of the Trochilidae* (hummingbirds, 1849 to
1861); Polydore Roux, *Crustacés de la Méditerranée* (1828).

## Searching Commons from a script

The Commons API returns the license with each file. Send a descriptive User-Agent, make one request
at a time, and pause between downloads; the server answers HTTP 429 to fast clients.

```text
https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6
  &gsrsearch=Gould+Birds+of+Europe+owl&prop=imageinfo&iiprop=url|size|extmetadata
  &iiurlwidth=2400&format=json
```

`extmetadata.LicenseShortName` gives the license, `Artist` and `DateTimeOriginal` give the credit,
and `thumburl` gives a 2,400-pixel copy, which is enough for a 1,200-pixel cover.

## Record the source

```text
Tawny owl, plate from John Gould, The Birds of Europe, vol. 1 (London, 1837).
Wikimedia Commons, File:GouldBirdsEuropeITawny_Owl.jpg, marked Public domain.
https://commons.wikimedia.org/wiki/File:GouldBirdsEuropeITawny_Owl.jpg
Why an owl: ...
```
