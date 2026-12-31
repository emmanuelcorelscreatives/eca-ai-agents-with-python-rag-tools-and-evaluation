import warnings
warnings.filterwarnings("ignore")

"""Print the refund answer from a script, with no service contract."""

from pilot_api.agent import answer

print("SCRIPT ANSWER:", answer("Can I get a refund after 45 days?"))
print("HEALTH CHECK: none")
print("TYPED REQUEST: none")
print("STREAMING: none")
