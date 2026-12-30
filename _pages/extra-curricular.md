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

{% if site.travels.size > 0 %}
<div class="travel-grid">
  {% assign trips = site.travels | sort: "date" | reverse %}
  {% for trip in trips %}
    <a class="travel-card" href="{{ trip.url | relative_url }}">
      {% if trip.cover %}
        <img src="{{ trip.cover | relative_url | escape }}" alt="" loading="lazy" />
      {% endif %}
      <div class="travel-card__caption">
        <h3>{{ trip.title | escape }}</h3>
        <time datetime="{{ trip.date | date: '%Y-%m-%d' }}">{{ trip.date | date: "%B %-d, %Y" }}</time>
      </div>
    </a>
  {% endfor %}
</div>
{% endif %}
