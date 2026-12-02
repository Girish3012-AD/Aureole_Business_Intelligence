# Decision Log
| ID | Decision | Reason |
|---|---|---|
| D1 | Rebuild rather than recover | Earlier workspace and requirements document unavailable; user instructed "yes build" |
| D2 | 20 areas taken from the list in the continuation prompt §5 | Original requirements doc missing |
| D3 | Fictional capital-equipment manufacturer (packers, fillers, labelers) | Prompts imply equipment, installation, warranty, AMC, spares; real business unconfirmed |
| D4 | Test DB = SQLite; PostgreSQL DDL written separately | No PostgreSQL / no network; PG marked unverified |
| D5 | Raw defects limited to recoverable kinds + invalid references | Enables exact reconciliation vs canonical |
| D6 | Only one ML model built | Others lack signal/justification on synthetic data |
| D7 | Git commits made locally; push not possible | No credentials/network |
