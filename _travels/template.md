---
# Copy to _travels/<slug>.md. The filename sets the URL /travels/<slug>/.
# Fill in the trip details and set published to true when ready.
published: false
layout: single
author_profile: true
title: "Trip title"
date: 2026-01-01
# Uncomment after adding your photo to images/travels/.
# cover: /images/travels/your-photo.jpg
# cover_alt: "Describe the photo"
---

{% if page.cover %}
![{{ page.cover_alt }}]({{ page.cover | relative_url }})
{% endif %}

Write your travel notes here.

[← Back to Travels]({{ '/extra-curricular/' | relative_url }}#travels)
