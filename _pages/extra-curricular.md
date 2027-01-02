---
layout: archive
title: "Miscellaneous"
hide_title: true
permalink: /extra-curricular/
author_profile: true
fencing:
  - { id: hall, width: 1086, height: 724, alt: "Teammates watching a bout in a wood-panelled hall" }
  - { id: bout, width: 2400, height: 1600, small_width: 1200, alt: "Two fencers lunging towards each other on the piste" }
  - { id: shield, width: 1800, height: 2400, small_width: 900, alt: "The Varsity Match shield with engraved brass plaques" }
  - { id: candles, width: 2400, height: 1800, small_width: 1200, alt: "Lighting candles on a chocolate cake around a table" }
  - { id: varsity-cake, width: 2400, height: 1800, small_width: 1200, alt: "A cake celebrating the 2025 Oxford and Cambridge Varsity Match" }
---

<h2 id="fencing">Fencing</h2>
<hr />

I used to be a member of the Oxford University Women's Blues Fencing Team, where I made many cherished memories.

<div class="fencing-wall">
  {% for photo in page.fencing %}
    {% assign filename = photo.id | append: '.webp' %}
    {% assign full = '/images/fencing/' | append: filename | relative_url %}
    <a href="{{ full }}" aria-label="Enlarge {{ photo.alt | escape }}"{% if photo.height > photo.width %} class="fencing-wall__portrait"{% endif %}>
      <img src="{{ full }}" width="{{ photo.width }}" height="{{ photo.height }}"
           {% if photo.small_width %}
           srcset="{{ '/images/fencing/small/' | append: filename | relative_url }} {{ photo.small_width }}w, {{ full }} {{ photo.width }}w"
           sizes="auto, (max-width: 600px) 46vw, 30vw"
           {% endif %}
           alt="{{ photo.alt | escape }}" loading="lazy" decoding="async">
    </a>
  {% endfor %}
</div>
{% include photo-viewer.html title="Fencing" %}

<h2 id="travels">Travels</h2>
<hr />

I love exploring new cities and landscapes, and friends past and present have inspired me to document my travels here as I learn photography. Look out for a few little surprises I've hidden along the way!

{% if site.travels.size > 0 %}
{% assign trips = site.travels | where_exp: "trip", "trip.travel_parent == nil" | sort: "date" | reverse %}
{% include travel-map.html trips=trips %}

<div class="travel-grid">
  {% for trip in trips %}
    {% assign album = site.data.travels[trip.slug] %}
    <article class="travel-card">
      <a href="{{ trip.url | relative_url }}">
        {% include travel-cover.html trip=trip album=album %}
        <div class="travel-card__caption">
          <h3>{{ trip.title | escape }}</h3>
          <time datetime="{{ trip.date | date: '%Y-%m' }}">{{ trip.date | date: "%B %Y" }}</time>
        </div>
      </a>
      {% if album %}
        {% include travel-palette.html colors=album.palette label=trip.title %}
      {% endif %}
    </article>
  {% endfor %}
</div>
{% endif %}
