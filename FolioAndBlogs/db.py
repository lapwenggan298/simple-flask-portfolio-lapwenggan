from flask import current_app, g
import click
import atexit
import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

# to run, input flask --app appName init-db

# Pooling
def get_db():
    """Borrow a connection from the pool."""
    if 'db' not in g:
        pool = current_app.extensions['db_pool']
        g.db = pool.getconn()

    return g.db

def close_db(e=None):
    """Return the databse connection to the pool at the end of the request."""
    db = g.pop('db', None)

    if db is not None:
        pool = current_app.extensions['db_pool']
        pool.putconn(db)

# App Init
def init_app(app):
    """Initialize connection pool and register teardown/CLI functions."""

    # Build Connection String from the app.config
    conninfo = (
        f"host={app.config['DB_HOST']} "
        f"dbname={app.config['DB_NAME']} "
        f"user={app.config['DB_USER']} "
        f"password={app.config['DB_PASSWORD']} "
        f"port={app.config['DB_PORT']} "
    )

    # Create the pool
    # min_size: keep at least 2 connections open at all times, max_size: allow up to 10 connections during heavier traffic
    # kwargs: ensures that every connection returns dictionaries so that g.user['id'] works.
    pool = ConnectionPool(
        conninfo = conninfo,
        min_size = 2,
        max_size = 10,
        kwargs={'row_factory':dict_row} 
    )

    # store pool in Flask's official extension dictionary
    app.extensions['db_pool'] = pool

    # Register pool's close method to run when the python interpreter exits ensuring background threads are joined cleanly before shutdown
    atexit.register(pool.close)

    # run close_db after every request
    app.teardown_appcontext(close_db)

    app.cli.add_command(init_db_command)

# CLI using click
@click.command('init-db')
def init_db_command():
    """Clear existing data if exists, and create tables"""

    # Because Flask pushes an app context for CLI commands, we can safely use current_app to get our config! - Qwen
    conninfo = (
        f"host={current_app.config['DB_HOST']} "
        f"dbname={current_app.config['DB_NAME']} "
        f"user={current_app.config['DB_USER']} "
        f"password={current_app.config['DB_PASSWORD']} "
        f"port={current_app.config['DB_PORT']}"
    )
    
    try:
        # From psycopg documentation and Qwen
        with psycopg.connect(conninfo) as conn:
            with current_app.open_resource('schema.sql') as f:
                sql_script = f.read().decode('utf-8')

            conn.execute(sql_script)
            conn.commit()
            
        click.echo("Initialized the database successfully.")

    except psycopg.Error as e:
        click.echo(f"Database error occurred: {e}")

    except Exception as e:
        click.echo(f"An error occured: {e}")
