from reviable.adapters.local_ai import read_note
from reviable.adapters.pack import load_pack

pack = load_pack("packs/education.yaml")
note = "Ira is a graduate and can pay up to 40k. Wants Saturdays only."

for finding in read_note(note, pack):
    print(finding.name, "=", finding.value, "| because:", finding.quote)