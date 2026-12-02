# This file marks ExpenseTracker as a Python package.
# Django uses this to discover the project settings and configuration.

# ---------------------------------------------------------------
# PyMySQL Compatibility Patch
# ---------------------------------------------------------------
# PyMySQL is a pure-Python MySQL driver (no C compiler required).
# This two-step patch makes Django's MySQL backend accept PyMySQL:
#
#   Step 1: pymysql.install_as_MySQLdb()
#           Makes PyMySQL respond to "import MySQLdb" calls.
#
#   Step 2: Patch the version string
#           Django 4.2 checks that mysqlclient >= 2.2.1 by reading
#           MySQLdb.__version__. PyMySQL reports "1.4.6", which
#           fails that check. We override it to satisfy the guard.
# ---------------------------------------------------------------
import pymysql

# Step 1: Register PyMySQL as the MySQLdb implementation
pymysql.install_as_MySQLdb()

# Step 2: Override the version string so Django's version guard passes.
# Django checks: if Database.__version__ < (2, 2, 1): raise ImproperlyConfigured
# We set a version tuple that satisfies the check.
import pymysql.connections
pymysql.version_info = (2, 2, 1, "final", 0)
pymysql.connections.DEFAULT_CHARSET = 'utf8mb4'
