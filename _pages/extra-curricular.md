---
layout: archive
title: "Others"
permalink: /extra-curricular/
author_profile: true
---

<h2 id="fencing">Fencing</h2>
<hr />

I used to be a member of the Oxford University Women's Blues Fencing Team, where I made many cherished memories.

<h2 id="travels">Travels</h2>
<hr />

I love exploring new cities and landscapes, and friends past and present have inspired me to document my travels here as I learn photography.

{% if site.travels.size > 0 %}
<div class="travel-grid">
  {% assign trips = site.travels | sort: "date" | reverse %}
  {% for trip in trips %}
    {% assign album = site.data.travels[trip.slug] %}
    {% assign cover = album.photos.first %}
    {% if album and trip.cover %}
      {% assign cover = album.photos | where: 'id', trip.cover | first | default: cover %}
    {% endif %}
    <article class="travel-card">
      <a href="{{ trip.url | relative_url }}">
        {% if cover %}
          {% capture folder %}/images/travels/{{ trip.slug }}/{% if cover.small_width %}small/{% endif %}{% endcapture %}
          <img src="{{ folder | append: cover.id | append: '.webp' | relative_url }}" alt="" loading="lazy" />
        {% elsif trip.cover %}
          <img src="{{ trip.cover | relative_url | escape }}" alt="" loading="lazy" />
        {% endif %}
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
