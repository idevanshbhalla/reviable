from reviable.adapters.pack import load_pack
from reviable.application.notes import Finding, sort_findings

pack = load_pack("packs/education.yaml")
note = "Asha can pay up to 40k"

honest = Finding(kind="need", name="fee_inr", quote="up to 40k", value="40000")
made_up = Finding(kind="need", name="fee_inr", quote="up to 90k", value="90000")

usable, unclear = sort_findings([honest, made_up], note, pack)
print("Keep:", [finding.quote for finding in usable])
print("Throw away:", unclear)