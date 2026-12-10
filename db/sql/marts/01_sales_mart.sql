CREATE SCHEMA IF NOT EXISTS marts;

CREATE MATERIALIZED VIEW marts.sales_mart as
    SELECT
        il.invoice_line_id,
        i.invoice_id,
        il.track_id,
        c.customer_id,
        i.invoice_date,
        i.billing_country,
        c.first_name,
        c.last_name,
        t.name as track_name,
        t.album_id,
        al.title as album_title,
        al.artist_id,
        ar.name as artist_name,
        t.genre_id,
        g.name as genre,
        il.unit_price,
        il.quantity,
        (il.unit_price * il.quantity) as line_revenue
    FROM
        invoice_line as il
    JOIN
        invoice as i ON il.invoice_id = i.invoice_id
    JOIN
        customer as c on i.customer_id = c.customer_id
    JOIN
        track as t on il.track_id = t.track_id
    LEFT JOIN
        genre as g on t.genre_id = g.genre_id
    LEFT JOIN
        album as al on t.album_id = al.album_id
    LEFT JOIN
        artist as ar on al.artist_id = ar.artist_id;
