-- Attribute submissions to the advertised property. Preserve cities with no leads.
SELECT p.city, COUNT(l.lead_id) AS enquiries
FROM properties AS p
LEFT JOIN leads AS l ON l.property_id = p.property_id
GROUP BY p.city
ORDER BY enquiries DESC, p.city;
