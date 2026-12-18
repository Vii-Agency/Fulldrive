# FullDrive Service – fulldrive.ee

Staatiline veebileht: **Land Roveri ja Jaguari hooldus ning remont Tartus**. Lisaks hooldab ja remondib töökoda ka teisi automarke.

## Ülesehitus

```
src/            generaator (muuda sisu siin)
  content.py    kõik tekstid: ettevõtte andmed, teenused, margid, KKK, galerii
  build.py      lehtede mallid, SEO, schema.org, sitemap
  static/       CSS, JS, fondid, logod, fotod (kopeeritakse kausta docs/assets)
docs/           valmis sait, mis avaldatakse (genereeritud, käsitsi ära muuda)
netlify.toml    Netlify seadistus (avaldatakse kaust docs/)
```

## Muutmine

1. Muuda faile `src/content.py` (tekstid) või `src/static/` (stiil, fotod).
2. Ehita sait uuesti:

   ```bash
   cd src
   python3 build.py ../docs
   ```

3. Tee commit nii `src/` kui ka `docs/` muudatustest.

Python 3, lisapakette pole vaja. Eelvaate saamiseks ilma serverita lisa lõppu `--preview`. Siis lõpevad sisemised lingid `index.html`-iga, aga eelvaadet **ära** avalda.

## Avaldamine

- **GitHub Pages:** Settings → Pages → Source: *Deploy from a branch*, haru `main`, kaust `/docs`. Oma domeen lisa samas (Custom domain).
- **Netlify:** ühenda repo, `netlify.toml` määrab avaldamiskaustaks `docs/`. Päringuvorm kasutab Netlify Forms'i.
- **Muu majutus:** laadi kausta `docs/` sisu domeeni juurkausta. Siis tuleb vormi `action` vahetada (nt Formspree).

## Enne avalikustamist

- [ ] Postiindeks (`[POSTIINDEKS]` failis `content.py`) ja Facebooki link
- [ ] Privaatsuslehel päringute säilitamise aeg
- [ ] Klient kinnitab tehnilised väited (mudelikoodid, I-PACE, garantii sõnastus)
- [ ] `assets/turvaline-partner.svg` (Võlausaldajate Liidu märk) lisada kausta `src/static/`
- [ ] Google Search Console ja Bing Webmaster Tools: lisa domeen ja esita `sitemap.xml`

## Fotod

- `static/foto/galerii/`: FullDrive'i töökoja enda fotod
- `static/foto/land-rover.webp`, `jaguar.webp`, `foto/margid/*`: illustreerivad fotod Unsplashist (Unsplash License, tasuta ärikasutus, viitamist ei nõuta)
