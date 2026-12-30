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
  {% assign trips = site.travels | where_exp: "trip", "trip.travel_parent == nil" | sort: "date" | reverse %}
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
