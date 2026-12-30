"""Production swap from SqliteSaver to PostgresSaver.

The lab does not open a PostgreSQL server. Both savers implement the same
checkpointer interface, so the graph compile call stays the same.
"""

# Local lab:
# from langgraph.checkpoint.sqlite import SqliteSaver
# with SqliteSaver.from_conn_string("out/checkpoints.sqlite") as saver:
#     graph = build_graph(saver)

# Production:
# from langgraph.checkpoint.postgres import PostgresSaver
# with PostgresSaver.from_conn_string(os.environ["POSTGRES_URI"]) as saver:
#     saver.setup()
#     graph = build_graph(saver)

PRODUCTION_SWAP = (
    "Replace SqliteSaver.from_conn_string with PostgresSaver.from_conn_string, "
    "call saver.setup() once, and keep the same thread_id and compile(checkpointer=saver)."
)
