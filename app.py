from flask import Flask, render_template, url_for, redirect, request, flash
from flask_mysqldb import MySQL
import MySQLdb.cursors 
import os

app = Flask(__name__)

app.secret_key = 'clave_secreta'
app.config['MYSQL_HOST'] = 'prueba.caywqcgapxl5.us-east-1.rds.amazonaws.com'
app.config['MYSQL_PORT'] = 3306
app.config['MYSQL_USER'] = 'admin'
app.config['MYSQL_PASSWORD'] = 'juanchi123!'
app.config['MYSQL_DB'] = 'prueba'

mysql = MySQL(app)


def ensure_table():
    cur = mysql.connection.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            fecha DATE NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """)
    mysql.connection.commit()
    cur.close()


@app.route('/', methods=['GET', 'POST'])
def index():
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)  # 👈 devuelve dict
    if request.method == 'POST':
        name = request.form.get('name')
        if not name:
            flash(' El nombre es requerido', 'error')
            return redirect(url_for('index'))
        # Insert with server-side current date
        cur.execute("INSERT INTO items (name, fecha) VALUES (%s, CURDATE())", (name,))
        mysql.connection.commit()
        cur.close()
        flash(' Nombre agregado correctamente', 'success')
        return redirect(url_for('index'))

    q = request.args.get('q')
    fecha_q = request.args.get('fecha')
    if fecha_q:
        # Compare only the DATE part in case 'fecha' is DATETIME in the DB
        cur.execute("SELECT id, name, fecha FROM items WHERE DATE(fecha) = %s ORDER BY id", (fecha_q,))
    elif q:
        # Search only by name when using the free-text q parameter
        cur.execute(
            "SELECT id, name, fecha FROM items WHERE name LIKE %s ORDER BY id",
            (f"%{q}%",),
        )
    else:
        cur.execute("SELECT id, name, fecha FROM items ORDER BY id ASC")

    items = cur.fetchall()
    cur.close()
    return render_template('index.html', items=items)


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    if request.method == 'POST':
        name = request.form.get('name')
        fecha = request.form.get('fecha')
        if not name:
            flash('El nombre es requerido', 'error')
            return redirect(url_for('edit', id=id))
        if fecha:
            cur.execute("UPDATE items SET name = %s, fecha = %s WHERE id = %s", (name, fecha, id))
        else:
            cur.execute("UPDATE items SET name = %s, fecha = NULL WHERE id = %s", (name, id))
        mysql.connection.commit()
        cur.close()
        flash(' Nombre actualizado correctamente', 'success')
        return redirect(url_for('index'))

    cur.execute("SELECT id, name, fecha FROM items WHERE id = %s", (id,))
    item = cur.fetchone()
    cur.close()

    if not item:
        flash(' El elemento no existe', 'error')
        return redirect(url_for('index'))

    return render_template('form.html', item=item)


@app.route('/delete/<int:id>')
def delete(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM items WHERE id = %s", (id,))
    mysql.connection.commit()
    cur.close()
    flash('🗑️ Elemento eliminado correctamente', 'success')
    return redirect(url_for('index'))


# --- INICIO DEL SERVIDOR ---
if __name__ == '__main__':
    with app.app_context():
        ensure_table()
    app.run(debug=True)
