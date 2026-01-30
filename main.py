import pandas as pd
import sqlite3
from flask import Flask, request, jsonify

# ---  READING EXCEL & CREATING ANNUAL DF ---

# load data
df1 = pd.read_excel("ohio_production.xls")
# print(df)
# print(df.columns)
selected_columns = ['API WELL  NUMBER', 'Production Year', 'QUARTER 1,2,3,4', 'OIL', 'GAS', 'BRINE']
df = df1[selected_columns]
df.columns = ["api_well_number", "year", "quarter", "oil", "gas", "brine"]

# Sum quarterly into annual totals
annual_df = (
    df.groupby("api_well_number", as_index=False)[["oil", "gas", "brine"]]
      .sum()
)
# print(annual_df)
# annual_df.to_excel('test output.xlsx')


# --- SAVE INTO SQLITE DB ---

conn = sqlite3.connect("ohio_production.db")
annual_df.to_sql("annual_production", conn, if_exists="replace", index=False)
conn.close()

# --- PART 3: FLASK API ---

app = Flask(__name__)
DB_NAME = "ohio_production.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # allows column-name access
    return conn


@app.route("/data", methods=["GET"])
def get_annual_data():
    well = request.args.get("well")

    if not well:
        return jsonify({"error": "well query parameter is required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT oil, gas, brine
        FROM annual_production
        WHERE api_well_number = ?
        """,
        (well,)
    )

    row = cursor.fetchone()
    conn.close()

    if row is None:
        return jsonify({"error": "well not found"}), 404

    return jsonify({
        "oil": row["oil"],
        "gas": row["gas"],
        "brine": row["brine"]
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)

