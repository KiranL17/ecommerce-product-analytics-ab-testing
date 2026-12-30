SELECT variant, COUNT(*) AS assigned,
 COUNT(*) FILTER (WHERE view) AS viewed,
 COUNT(*) FILTER (WHERE cart) AS added_to_cart,
 COUNT(*) FILTER (WHERE checkout) AS checked_out,
 COUNT(*) FILTER (WHERE purchase) AS purchased,
 AVG(purchase::int) AS conversion_rate, SUM(revenue) AS revenue
FROM users GROUP BY variant ORDER BY variant;
