"""Build assets/mcl-sample.js: the Constructed Ferngrove lineage graph.

Everything here is CONSTRUCTED (Ferngrove Market is a fictional grocery chain). The shape follows
a common warehouse layering (raw -> staging -> intermediate -> marts -> metrics -> dashboards,
ML features and exports). Ground truth is column level on every edge. Each edge also records HOW
lineage could capture it (parsed SQL, emitted OpenLineage run events, a manual entry, or nothing
at all = "dark"), and whether that capture carries column detail. That assignment is a simulated
parameter and is labelled as such on the widget.

Run: python3 materials/build-mcl-sample.py   (writes assets/mcl-sample.js with json.dumps)
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "mcl-sample.js")

OWNERS = [
    "Store Ops data", "Finance analytics", "Ecom engineering", "Loyalty team",
    "Supply chain analytics", "Data platform", "Merchandising", "Marketing analytics",
    "Data science",
]
O = {n: i for i, n in enumerate(OWNERS)}

# node spec: id, label, kind, owner_after, owner_found(bool), cert_found, cert_after,
#            days since last verified, consumers, cols {col: [upstream "node.col", ...]}
N = []


def node(nid, label, kind, owner, found=False, cf=False, ca=False, days=400, cons=(), cols=None):
    N.append(dict(id=nid, label=label, kind=kind, owner=owner, found=found, cf=cf, ca=ca,
                  days=days, cons=list(cons), cols=cols or {}))


def same(src, names):
    return {c: [src + "." + c] for c in names}


# ---------------- raw (loaded from source systems) ----------------
node("raw.pos_transactions", "POS transactions", "raw", "Store Ops data", True, days=210,
     cols={c: [] for c in ["txn_id", "store_id", "txn_ts", "customer_card", "tender_type", "total_amount"]})
node("raw.pos_line_items", "POS line items", "raw", "Store Ops data", True, days=210,
     cols={c: [] for c in ["txn_id", "line_no", "sku", "qty", "unit_price", "net_amount", "vat_amount", "discount_amount"]})
node("raw.pos_stores", "POS store list", "raw", "Store Ops data", days=500,
     cols={c: [] for c in ["store_id", "store_name", "region", "opened_on", "floor_area"]})
node("raw.loyalty_members", "Loyalty members", "raw", "Loyalty team", True, days=120,
     cols={c: [] for c in ["member_id", "card_no", "email_hash", "joined_on", "tier"]})
node("raw.loyalty_events", "Loyalty app events", "raw", "Loyalty team", True, days=120,
     cols={c: [] for c in ["event_id", "member_id", "event_ts", "event_type", "points"]})
node("raw.supplier_products", "Supplier product feed", "raw", "Supply chain analytics", days=640,
     cols={c: [] for c in ["sku", "supplier_id", "product_name", "category", "pack_size"]})
node("raw.supplier_deliveries", "Supplier deliveries", "raw", "Supply chain analytics", days=640,
     cols={c: [] for c in ["delivery_id", "supplier_id", "sku", "store_id", "qty_ordered", "qty_delivered", "delivered_on"]})
node("raw.supplier_prices", "Supplier cost prices", "raw", "Supply chain analytics", days=640,
     cols={c: [] for c in ["sku", "supplier_id", "cost_price", "valid_from"]})
node("raw.ecom_orders", "Ecom orders", "raw", "Ecom engineering", True, days=60,
     cols={c: [] for c in ["order_id", "customer_id", "placed_ts", "status", "order_total", "delivery_fee"]})
node("raw.ecom_order_lines", "Ecom order lines", "raw", "Ecom engineering", True, days=60,
     cols={c: [] for c in ["order_id", "line_no", "sku", "qty", "line_amount", "refund_amount"]})
node("raw.ecom_customers", "Ecom customers", "raw", "Ecom engineering", True, days=60,
     cols={c: [] for c in ["customer_id", "email_hash", "created_on", "loyalty_card"]})
node("raw.promo_calendar", "Promo calendar (sheet)", "raw", "Merchandising", days=900,
     cols={c: [] for c in ["promo_id", "sku", "start_date", "end_date", "discount_pct"]})
node("raw.store_targets", "Store targets (sheet)", "raw", "Finance analytics", True, days=300,
     cols={c: [] for c in ["store_id", "week_start", "sales_target"]})
node("raw.stock_counts", "Stock counts", "raw", "Store Ops data", days=500,
     cols={c: [] for c in ["store_id", "sku", "count_date", "on_hand", "waste_qty"]})

# ---------------- staging ----------------
node("stg.pos_transactions", "stg POS transactions", "staging", "Data platform", days=210, cols={
    **same("raw.pos_transactions", ["txn_id", "store_id", "tender_type", "total_amount"]),
    "txn_date": ["raw.pos_transactions.txn_ts"], "card_no": ["raw.pos_transactions.customer_card"]})
node("stg.pos_line_items", "stg POS line items", "staging", "Data platform", days=210, cols={
    **same("raw.pos_line_items", ["txn_id", "line_no", "sku", "qty"]),
    "net_sales": ["raw.pos_line_items.net_amount"], "vat": ["raw.pos_line_items.vat_amount"],
    "discount": ["raw.pos_line_items.discount_amount"],
    "gross_sales": ["raw.pos_line_items.net_amount", "raw.pos_line_items.vat_amount"]})
node("stg.stores", "stg stores", "staging", "Data platform", days=500,
     cols=same("raw.pos_stores", ["store_id", "store_name", "region", "opened_on", "floor_area"]))
node("stg.loyalty_members", "stg loyalty members", "staging", "Data platform", days=120,
     cols=same("raw.loyalty_members", ["member_id", "card_no", "email_hash", "joined_on", "tier"]))
node("stg.loyalty_events", "stg loyalty events", "staging", "Data platform", days=120, cols={
    **same("raw.loyalty_events", ["event_id", "member_id", "event_type", "points"]),
    "event_date": ["raw.loyalty_events.event_ts"]})
node("stg.products", "stg products", "staging", "Data platform", days=640,
     cols=same("raw.supplier_products", ["sku", "supplier_id", "product_name", "category", "pack_size"]))
node("stg.deliveries", "stg deliveries", "staging", "Data platform", days=640,
     cols=same("raw.supplier_deliveries", ["delivery_id", "supplier_id", "sku", "store_id", "qty_ordered", "qty_delivered", "delivered_on"]))
node("stg.supplier_prices", "stg supplier prices", "staging", "Data platform", days=640,
     cols=same("raw.supplier_prices", ["sku", "supplier_id", "cost_price", "valid_from"]))
node("stg.ecom_orders", "stg ecom orders", "staging", "Ecom engineering", True, days=60, cols={
    **same("raw.ecom_orders", ["order_id", "customer_id", "status", "order_total", "delivery_fee"]),
    "order_date": ["raw.ecom_orders.placed_ts"]})
node("stg.ecom_order_lines", "stg ecom order lines", "staging", "Ecom engineering", True, days=60, cols={
    **same("raw.ecom_order_lines", ["order_id", "line_no", "sku", "qty"]),
    "net_sales": ["raw.ecom_order_lines.line_amount"], "refunds": ["raw.ecom_order_lines.refund_amount"]})
node("stg.ecom_customers", "stg ecom customers", "staging", "Ecom engineering", True, days=60, cols={
    **same("raw.ecom_customers", ["customer_id", "email_hash", "created_on"]),
    "card_no": ["raw.ecom_customers.loyalty_card"]})
node("stg.promos", "stg promos", "staging", "Merchandising", days=900,
     cols=same("raw.promo_calendar", ["promo_id", "sku", "start_date", "end_date", "discount_pct"]))
node("stg.store_targets", "stg store targets", "staging", "Finance analytics", days=300,
     cols=same("raw.store_targets", ["store_id", "week_start", "sales_target"]))
node("stg.stock_counts", "stg stock counts", "staging", "Data platform", days=500,
     cols=same("raw.stock_counts", ["store_id", "sku", "count_date", "on_hand", "waste_qty"]))

# ---------------- intermediate ----------------
P, PT, E, EO = "stg.pos_line_items.", "stg.pos_transactions.", "stg.ecom_order_lines.", "stg.ecom_orders."
node("int.sales_lines", "int sales lines (both channels)", "intermediate", "Data platform", days=210, cols={
    "line_key": [P + "txn_id", P + "line_no", PT + "txn_id", E + "order_id", E + "line_no", EO + "order_id"],
    "sale_date": [PT + "txn_date", EO + "order_date"], "store_id": [PT + "store_id"],
    "sku": [P + "sku", E + "sku"], "qty": [P + "qty", E + "qty"],
    "net_sales": [P + "net_sales", E + "net_sales"], "gross_sales": [P + "gross_sales", E + "net_sales"],
    "vat": [P + "vat"], "discount": [P + "discount"], "refunds": [E + "refunds"],
    "card_no": [PT + "card_no"], "customer_id": [EO + "customer_id"]})
node("int.customer_identity", "int customer identity (Spark)", "intermediate", "Loyalty team", days=120, cols={
    "person_id": ["stg.loyalty_members.member_id", "stg.ecom_customers.customer_id",
                  "stg.loyalty_members.card_no", "stg.ecom_customers.card_no",
                  "stg.loyalty_members.email_hash", "stg.ecom_customers.email_hash"],
    "card_no": ["stg.loyalty_members.card_no"], "customer_id": ["stg.ecom_customers.customer_id"],
    "tier": ["stg.loyalty_members.tier"], "joined_on": ["stg.loyalty_members.joined_on"]})
node("int.product_costs", "int product costs", "intermediate", "Supply chain analytics", days=640, cols={
    "sku": ["stg.products.sku", "stg.supplier_prices.sku"],
    "cost_price": ["stg.supplier_prices.cost_price", "stg.supplier_prices.valid_from"],
    "category": ["stg.products.category"], "supplier_id": ["stg.products.supplier_id"]})
node("int.promo_days", "int promo days", "intermediate", "Merchandising", days=900, cols={
    "sku": ["stg.promos.sku"], "promo_date": ["stg.promos.start_date", "stg.promos.end_date"],
    "discount_pct": ["stg.promos.discount_pct"], "promo_id": ["stg.promos.promo_id"]})
node("int.stock_flows", "int stock flows (Spark)", "intermediate", "Supply chain analytics", days=500, cols={
    "store_id": ["stg.deliveries.store_id", "stg.stock_counts.store_id"],
    "sku": ["stg.deliveries.sku", "stg.stock_counts.sku"],
    "day": ["stg.deliveries.delivered_on", "stg.stock_counts.count_date"],
    "received": ["stg.deliveries.qty_delivered"], "on_hand": ["stg.stock_counts.on_hand"],
    "waste": ["stg.stock_counts.waste_qty"]})
node("int.returns", "int returns", "intermediate", "Ecom engineering", True, days=60, cols={
    "order_id": [E + "order_id", EO + "order_id"], "sku": [E + "sku"], "refunds": [E + "refunds"],
    "order_date": [EO + "order_date"]})
node("int.baskets", "int baskets", "intermediate", "Data platform", days=210, cols={
    "basket_id": [PT + "txn_id", EO + "order_id"], "basket_date": [PT + "txn_date", EO + "order_date"],
    "basket_value": [PT + "total_amount", EO + "order_total"], "store_id": [PT + "store_id"],
    "card_no": [PT + "card_no"], "items": ["int.sales_lines.qty", "int.sales_lines.line_key"]})

# ---------------- marts ----------------
node("mart.dim_store", "dim_store", "mart", "Store Ops data", cf=True, ca=True, days=45,
     cols=same("stg.stores", ["store_id", "store_name", "region", "opened_on", "floor_area"]))
node("mart.dim_product", "dim_product", "mart", "Merchandising", ca=True, days=640, cols={
    **same("stg.products", ["sku", "product_name", "category", "supplier_id"]),
    "cost_price": ["int.product_costs.cost_price"]})
node("mart.dim_customer", "dim_customer", "mart", "Loyalty team", days=120,
     cols=same("int.customer_identity", ["person_id", "tier", "joined_on"]))
node("mart.dim_date", "dim_date", "mart", "Data platform", True, cf=True, ca=True, days=30,
     cols={"date_day": [], "week_start": [], "is_holiday": []})
S = "int.sales_lines."
node("mart.fct_sales_daily", "fct_sales_daily", "mart", "Finance analytics", ca=True, days=210, cols={
    **{c: [S + c] for c in ["sale_date", "store_id", "sku", "qty", "net_sales", "gross_sales", "vat", "discount", "refunds"]},
    "region": ["mart.dim_store.region"]})
D = "mart.fct_sales_daily."
node("mart.fct_sales_weekly", "fct_sales_weekly", "mart", "Finance analytics", True, ca=True, days=210, cols={
    "week_start": [D + "sale_date", "mart.dim_date.week_start"], "store_id": [D + "store_id"],
    "region": [D + "region"], "net_sales": [D + "net_sales"], "gross_sales": [D + "gross_sales"],
    "refunds": [D + "refunds"], "qty": [D + "qty"]})
W = "mart.fct_sales_weekly."
node("mart.fct_margin", "fct_margin", "mart", "Finance analytics", ca=True, days=300, cols={
    "sale_date": [D + "sale_date"], "sku": [D + "sku"], "store_id": [D + "store_id"],
    "net_sales": [D + "net_sales"], "cost": [D + "qty", "mart.dim_product.cost_price"],
    "margin": [D + "net_sales", D + "qty", "mart.dim_product.cost_price"]})
node("mart.fct_basket", "fct_basket", "mart", "Marketing analytics", days=300, cols={
    "basket_date": ["int.baskets.basket_date"], "store_id": ["int.baskets.store_id"],
    "basket_value": ["int.baskets.basket_value"], "items": ["int.baskets.items"],
    "person_id": ["int.customer_identity.person_id", "int.baskets.card_no"]})
node("mart.fct_loyalty_activity", "fct_loyalty_activity", "mart", "Loyalty team", True, days=120, cols={
    "person_id": ["int.customer_identity.person_id"], "event_date": ["stg.loyalty_events.event_date"],
    "points": ["stg.loyalty_events.points"],
    "member_spend": ["mart.fct_basket.basket_value", "mart.fct_basket.person_id"]})
node("mart.fct_stock", "fct_stock", "mart", "Supply chain analytics", days=500,
     cols=same("int.stock_flows", ["day", "store_id", "sku", "on_hand", "waste", "received"]))
node("mart.fct_supplier_fill", "fct_supplier_fill (Spark)", "mart", "Supply chain analytics", days=640, cols={
    "supplier_id": ["stg.deliveries.supplier_id"], "week_start": ["stg.deliveries.delivered_on"],
    "fill_rate": ["stg.deliveries.qty_ordered", "stg.deliveries.qty_delivered"]})
node("mart.fct_promo_performance", "fct_promo_performance (Spark)", "mart", "Merchandising", days=900, cols={
    "promo_id": ["int.promo_days.promo_id"], "discount_pct": ["int.promo_days.discount_pct"],
    "promo_sales": [D + "net_sales", D + "sku", "int.promo_days.promo_date", "int.promo_days.sku"],
    "baseline_sales": [D + "net_sales", D + "sku"]})
node("mart.fct_store_targets", "fct_store_targets", "mart", "Finance analytics", True, ca=True, days=300, cols={
    **same("stg.store_targets", ["store_id", "week_start", "sales_target"]),
    "actual": [W + "net_sales", W + "store_id"]})
node("mart.fct_ecom_orders", "fct_ecom_orders", "mart", "Ecom engineering", True, days=60, cols={
    **same("stg.ecom_orders", ["order_id", "order_date", "status", "order_total", "delivery_fee"]),
    "refunds": ["int.returns.refunds"]})

# ---------------- metrics (semantic layer) ----------------
def metric(mid, label, owner, deps, found=False, cf=False, ca=False, days=300):
    node("metric." + mid, label, "metric", owner, found, cf, ca, days, cols={"value": deps})


metric("weekly_sales_finance", "Weekly sales (finance: net of refunds)", "Finance analytics",
       [W + "net_sales", W + "refunds", W + "week_start"], True, ca=True, days=210)
metric("weekly_sales_ops", "Weekly sales (ops: gross incl. VAT)", "Store Ops data",
       [W + "gross_sales", W + "week_start"], days=400)
metric("weekly_sales_ecom", "Weekly sales (ecom: orders placed)", "Ecom engineering",
       ["mart.fct_ecom_orders.order_total", "mart.fct_ecom_orders.order_date"], True, days=60)
metric("lfl_growth", "Like-for-like growth", "Finance analytics",
       [W + "net_sales", W + "store_id", "mart.dim_store.opened_on"], ca=True, days=210)
metric("gross_margin_pct", "Gross margin %", "Finance analytics",
       ["mart.fct_margin.margin", "mart.fct_margin.net_sales"], ca=True, days=300)
metric("basket_size", "Average basket", "Marketing analytics", ["mart.fct_basket.basket_value"])
metric("loyalty_share", "Loyalty share of sales", "Loyalty team",
       ["mart.fct_loyalty_activity.member_spend", W + "net_sales"], days=120)
metric("fill_rate", "Supplier fill rate", "Supply chain analytics", ["mart.fct_supplier_fill.fill_rate"], days=640)
metric("waste_pct", "Waste %", "Supply chain analytics", ["mart.fct_stock.waste", "mart.fct_stock.received"], days=500)
metric("promo_roi", "Promo ROI", "Merchandising",
       ["mart.fct_promo_performance.promo_sales", "mart.fct_promo_performance.baseline_sales",
        "mart.fct_promo_performance.discount_pct"], days=900)
metric("target_attainment", "Target attainment", "Finance analytics",
       ["mart.fct_store_targets.actual", "mart.fct_store_targets.sales_target"], ca=True, days=300)
metric("active_members", "Active members", "Loyalty team",
       ["mart.fct_loyalty_activity.person_id", "mart.fct_loyalty_activity.event_date"], days=120)

# ---------------- ML features and models ----------------
node("ml.feat_store_demand", "Feature: store demand", "ml", "Data science", days=150, cols={
    "units_7d": [D + "qty", D + "sale_date"], "on_hand": ["mart.fct_stock.on_hand"],
    "promo_flag": ["int.promo_days.discount_pct", "int.promo_days.promo_date"]})
node("ml.feat_customer_rfm", "Feature: customer RFM", "ml", "Data science", days=150, cols={
    "recency": ["mart.fct_basket.basket_date", "mart.fct_basket.person_id"],
    "frequency": ["mart.fct_basket.basket_date", "mart.fct_basket.person_id"],
    "monetary": ["mart.fct_basket.basket_value", "mart.fct_basket.person_id"]})
node("ml.feat_churn_signals", "Feature: churn signals", "ml", "Data science", days=150, cols={
    "days_since_event": ["mart.fct_loyalty_activity.event_date"], "points_30d": ["mart.fct_loyalty_activity.points"]})
node("ml.demand_forecast", "Model: demand forecast", "ml", "Data science", True, days=150,
     cons=["Supply planners"], cols={"forecast": ["ml.feat_store_demand.units_7d", "ml.feat_store_demand.on_hand", "ml.feat_store_demand.promo_flag"]})
node("ml.churn_model", "Model: churn score", "ml", "Data science", True, days=150,
     cons=["Loyalty marketing"], cols={"score": ["ml.feat_customer_rfm.recency", "ml.feat_customer_rfm.frequency",
                                                  "ml.feat_customer_rfm.monetary", "ml.feat_churn_signals.days_since_event",
                                                  "ml.feat_churn_signals.points_30d"]})

# ---------------- exports and notebooks ----------------
MF = "metric.weekly_sales_finance.value"
node("export.finance_weekly_xlsx", "Finance weekly workbook", "export", "Finance analytics", True, ca=True, days=210,
     cons=["Finance controllers"], cols={"sales": [MF], "margin": ["metric.gross_margin_pct.value"],
                                          "lfl": ["metric.lfl_growth.value"], "attainment": ["metric.target_attainment.value"]})
node("export.supplier_portal", "Supplier portal feed", "export", "Supply chain analytics", days=640,
     cons=["Supplier account managers", "Suppliers"], cols={"fill_rate": ["metric.fill_rate.value"],
                                                            "forecast": ["ml.demand_forecast.forecast"]})
node("export.store_manager_email", "Store manager email (Airflow)", "export", "Store Ops data", days=400,
     cons=["Store managers"], cols={"yesterday": [D + "net_sales", D + "store_id"], "waste": ["metric.waste_pct.value"]})
node("export.crm_sync", "CRM audience sync", "export", "Marketing analytics", days=300,
     cons=["Loyalty marketing"], cols={"churn_score": ["ml.churn_model.score"], "tier": ["mart.dim_customer.tier"]})
node("export.vat_extract", "Quarterly VAT extract", "export", "Finance analytics", days=380,
     cons=["Auditors", "Finance controllers"], cols={"vat": [D + "vat"], "gross": [D + "gross_sales"]})
node("export.ecom_trading_feed", "Ecom trading feed", "export", "Ecom engineering", days=60,
     cons=["Ecom trading team"], cols={"orders": ["metric.weekly_sales_ecom.value"], "refunds": ["mart.fct_ecom_orders.refunds"]})
node("nb.board_commentary", "Notebook: board commentary", "notebook", None, days=999,
     cols={"commentary": [W + "net_sales", W + "region"]})
node("nb.pricing_analysis", "Notebook: pricing analysis", "notebook", None, days=999,
     cols={"elasticity": ["mart.fct_margin.margin", D + "qty", "mart.dim_product.category"]})

# ---------------- dashboards ----------------
# (id, label, owner, owner_found, cert_found, cert_after, days, consumers, tiles)
DB = [
    ("board_pack", "Board pack (weekly)", "Finance analytics", True, False, True, 210, ["Board", "CEO", "CFO"],
     ["export.finance_weekly_xlsx.sales", "export.finance_weekly_xlsx.margin", "export.finance_weekly_xlsx.lfl",
      "nb.board_commentary.commentary"]),
    ("exec_overview", "Exec overview", "Finance analytics", False, True, True, 90, ["CEO", "CFO", "Regional directors"],
     [MF, "metric.gross_margin_pct.value", "metric.lfl_growth.value", "metric.loyalty_share.value"]),
    ("trading_weekly", "Trading weekly", "Finance analytics", True, False, True, 210, ["Regional directors", "Category buyers"],
     [MF, "metric.weekly_sales_ecom.value", "metric.target_attainment.value"]),
    ("store_scorecard", "Store scorecard", "Store Ops data", False, False, True, 400, ["Store managers", "Store ops leads"],
     ["metric.weekly_sales_ops.value", "metric.target_attainment.value", "metric.waste_pct.value"]),
    ("regional_sales", "Regional sales", "Store Ops data", False, False, False, 400, ["Regional directors"],
     [W + "net_sales", W + "region", W + "week_start"]),
    ("daily_flash", "Daily sales flash", "Store Ops data", True, False, False, 400, ["Store ops leads", "CEO"],
     [D + "net_sales", D + "sale_date", D + "region"]),
    ("lfl_tracker", "LFL tracker", "Finance analytics", False, False, True, 210, ["CFO", "Finance controllers"],
     ["metric.lfl_growth.value"]),
    ("margin_by_category", "Margin by category", "Merchandising", False, False, True, 300, ["Category buyers", "Merchandising"],
     ["metric.gross_margin_pct.value", "mart.fct_margin.sku", "mart.dim_product.category"]),
    ("category_sales", "Category sales", "Merchandising", False, False, False, 640, ["Category buyers"],
     [D + "net_sales", D + "sku", "mart.dim_product.category"]),
    ("promo_review", "Promo review", "Merchandising", False, False, False, 900, ["Merchandising", "Pricing team"],
     ["metric.promo_roi.value", "mart.fct_promo_performance.promo_id"]),
    ("pricing_watch", "Pricing watch", "Merchandising", False, False, False, 900, ["Pricing team"],
     ["nb.pricing_analysis.elasticity", "mart.dim_product.cost_price"]),
    ("basket_explorer", "Basket explorer", "Marketing analytics", False, False, False, 300, ["Marketing analytics"],
     ["metric.basket_size.value", "mart.fct_basket.items"]),
    ("loyalty_health", "Loyalty health", "Loyalty team", True, False, False, 120, ["Loyalty marketing", "CEO"],
     ["metric.active_members.value", "metric.loyalty_share.value"]),
    ("member_tiers", "Member tiers", "Loyalty team", False, False, False, 120, ["Loyalty marketing"],
     ["mart.dim_customer.tier", "mart.dim_customer.joined_on"]),
    ("churn_watch", "Churn watch", "Data science", False, False, False, 150, ["Loyalty marketing"],
     ["ml.churn_model.score"]),
    ("ecom_daily", "Ecom daily", "Ecom engineering", True, False, False, 60, ["Ecom trading team"],
     ["metric.weekly_sales_ecom.value", "mart.fct_ecom_orders.status"]),
    ("ecom_returns", "Ecom returns", "Ecom engineering", True, False, False, 60, ["Ecom trading team", "Finance controllers"],
     ["mart.fct_ecom_orders.refunds", "int.returns.sku"]),
    ("delivery_fees", "Delivery fee mix", "Ecom engineering", False, False, False, 60, ["Ecom trading team"],
     ["mart.fct_ecom_orders.delivery_fee"]),
    ("supplier_fill", "Supplier fill", "Supply chain analytics", False, False, False, 640, ["Supplier account managers"],
     ["metric.fill_rate.value"]),
    ("stock_cover", "Stock cover", "Supply chain analytics", False, False, False, 500, ["Supply planners"],
     ["mart.fct_stock.on_hand", "ml.demand_forecast.forecast"]),
    ("waste_tracker", "Waste tracker", "Supply chain analytics", False, False, False, 500, ["Store ops leads", "Supply planners"],
     ["metric.waste_pct.value"]),
    ("forecast_accuracy", "Forecast accuracy", "Data science", False, False, False, 150, ["Supply planners", "Data science"],
     ["ml.demand_forecast.forecast", D + "qty"]),
    ("target_tracker", "Target tracker", "Finance analytics", False, False, True, 300, ["Store managers", "Regional directors"],
     ["metric.target_attainment.value"]),
    ("vat_check", "VAT check", "Finance analytics", False, False, False, 380, ["Finance controllers"],
     [D + "vat", D + "gross_sales"]),
    ("discount_depth", "Discount depth", "Merchandising", False, False, False, 900, ["Pricing team"],
     [D + "discount", D + "net_sales"]),
    ("store_footfall", "Store sales density", "Store Ops data", False, False, False, 500, ["Store ops leads"],
     [W + "net_sales", "mart.dim_store.floor_area"]),
    ("weekly_ops", "Weekly ops sales", "Store Ops data", False, False, False, 400, ["Store managers"],
     ["metric.weekly_sales_ops.value"]),
    ("channel_mix", "Channel mix", "Marketing analytics", False, False, False, 300, ["CEO", "Marketing analytics"],
     [MF, "metric.weekly_sales_ecom.value"]),
    ("new_stores", "New store ramp-up", "Store Ops data", False, False, False, 500, ["Regional directors"],
     [W + "net_sales", "mart.dim_store.opened_on"]),
    ("legacy_sales_2019", "Legacy sales report (2019)", None, False, False, False, 999, ["Unknown"],
     [D + "net_sales", D + "store_id"]),
    ("tender_mix", "Tender mix", None, False, False, False, 999, ["Unknown"],
     ["int.baskets.basket_value", "int.baskets.basket_date"]),
    ("member_spend", "Member spend", "Loyalty team", False, False, False, 120, ["Loyalty marketing"],
     ["mart.fct_loyalty_activity.member_spend"]),
    ("customer_360", "Customer 360", "Marketing analytics", False, False, False, 300, ["Marketing analytics", "Loyalty marketing"],
     ["mart.dim_customer.person_id", "ml.feat_customer_rfm.monetary"]),
    ("store_list", "Store directory", "Store Ops data", False, True, True, 45, ["Store ops leads"],
     ["mart.dim_store.store_name", "mart.dim_store.region"]),
]
for (did, label, owner, found, cf, ca, days, cons, tiles) in DB:
    node("dash." + did, label, "dashboard", owner, found, cf, ca, days, cons,
         cols={"t%d" % (i + 1): [t] for i, t in enumerate(tiles)})

# owner_after: these stay unowned even after the ownership drive (orphans nobody will claim yet)
ORPHANS = {"nb.board_commentary", "nb.pricing_analysis", "dash.legacy_sales_2019", "dash.tender_mix",
           "raw.promo_calendar", "stg.promos", "int.promo_days", "dash.discount_depth"}

# ---------------- edge capture: HOW lineage could see each edge (SIMULATED assignment) ----------------
EMITTED_TARGETS = {"int.customer_identity", "int.stock_flows", "mart.fct_stock", "mart.fct_supplier_fill",
                   "ml.feat_store_demand", "ml.feat_customer_rfm", "ml.feat_churn_signals",
                   "ml.demand_forecast", "ml.churn_model", "mart.fct_promo_performance",
                   "export.store_manager_email"}
NO_COL_EMITTED = {"ml.demand_forecast", "ml.churn_model"}      # Python model code: no column facet
MANUAL_TARGETS = {"export.finance_weekly_xlsx", "export.supplier_portal", "export.crm_sync",
                  "dash.board_pack"}
DARK = {("nb.board_commentary", "dash.board_pack")}             # nobody ever wrote this one down
DARK_TARGETS = {"nb.board_commentary", "nb.pricing_analysis", "export.vat_extract"}
# parsed, but the BI query is custom SQL with SELECT * or dynamic SQL: table level only
STAR_TARGETS = {"dash.legacy_sales_2019", "dash.tender_mix", "dash.regional_sales", "dash.daily_flash",
                "dash.category_sales", "stg.ecom_order_lines", "dash.pricing_watch", "dash.vat_check"}
# BI tool lineage: dashboards built on extracts the connector cannot parse -> emitted? no: manual only
EXTRACT_DASH = {"dash.store_scorecard", "dash.weekly_ops", "dash.new_stores", "dash.store_footfall"}


def method(f, t):
    if (f, t) in DARK or t in DARK_TARGETS:
        return "dark"
    if t in MANUAL_TARGETS or t in EXTRACT_DASH:
        return "manual"
    if t in EMITTED_TARGETS:
        return "emitted"
    if t == "export.ecom_trading_feed":
        return "emitted"
    return "parsed"


def colknown(m, t):
    if m == "parsed":
        return t not in STAR_TARGETS
    if m == "emitted":
        return t not in NO_COL_EMITTED
    return False


ids = [n["id"] for n in N]
idx = {nid: i for i, nid in enumerate(ids)}
assert len(ids) == len(set(ids))

edges = {}
for n in N:
    for col, ups in n["cols"].items():
        for u in ups:
            src, scol = u.rsplit(".", 1)
            assert src in idx, u
            assert scol in N[idx[src]]["cols"], u
            key = (src, n["id"])
            edges.setdefault(key, []).append([list(N[idx[src]]["cols"]).index(scol), list(n["cols"]).index(col)])

CONS = sorted({c for n in N for c in n["cons"]})
out_nodes = []
for n in N:
    own = O[n["owner"]] if n["owner"] else -1
    out_nodes.append({
        "id": n["id"], "l": n["label"], "k": n["kind"], "c": list(n["cols"]),
        "of": own if n["found"] else -1,
        "oa": -1 if (n["id"] in ORPHANS or own < 0) else own,
        "cf": 1 if n["cf"] else 0, "ca": 1 if (n["ca"] or n["cf"]) else 0,
        "d": n["days"], "u": [CONS.index(c) for c in n["cons"]],
    })
out_edges = []
for (src, dst) in sorted(edges, key=lambda k: (idx[k[0]], idx[k[1]])):
    m = method(src, dst)
    out_edges.append({"f": idx[src], "t": idx[dst], "m": ["parsed", "emitted", "manual", "dark"].index(m),
                      "k": 1 if colknown(m, dst) else 0, "p": sorted(edges[(src, dst)])})

data = {"note": "Constructed Ferngrove example. Fictional grocery chain; every node, owner, date and "
                "capture method is constructed. Edge capture methods are a simulated assignment.",
        "asOf": "2026-11-16", "owners": OWNERS, "consumers": CONS, "methods": ["parsed", "emitted", "manual", "dark"],
        "nodes": out_nodes, "edges": out_edges}
js = "/* Constructed Ferngrove example - generated by materials/build-mcl-sample.py with json.dumps. */\n" \
     "window.MCL_DATA = " + json.dumps(data, separators=(",", ":")) + ";\n" \
     "if (typeof module !== 'undefined') { module.exports = window.MCL_DATA; }\n"
with open(OUT, "w") as fh:
    fh.write(js)
print("nodes", len(out_nodes), "edges", len(out_edges), "bytes", len(js))
from collections import Counter
print("kinds", Counter(n["k"] for n in out_nodes))
print("methods", Counter(data["methods"][e["m"]] for e in out_edges), "colknown", sum(e["k"] for e in out_edges))
print("owned found", sum(n["of"] >= 0 for n in out_nodes), "owned after", sum(n["oa"] >= 0 for n in out_nodes),
      "cert found", sum(n["cf"] for n in out_nodes), "cert after", sum(n["ca"] for n in out_nodes))
