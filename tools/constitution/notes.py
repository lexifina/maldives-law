"""Write constitution/notes.json: transitional provisions of Chapter XIV recorded as spent.

    python -X utf8 tools/constitution/notes.py          # writes constitution/notes.json (stdlib only)

A provision is recorded as spent only when its own text ties it to a one-off event or a fixed date and an official
source confirms that the event happened or that the date has passed. The sources are the Elections Commission's
reports on the 2008 presidential election and the 2009 People's Majlis election (elections.gov.mv). Other
transitional provisions are not recorded here.
"""
import json
from pathlib import Path

CONST = 'https://mvlaw.gov.mv/en/legislations/6/consolidations/1304'
PE2008 = 'https://elections.gov.mv/files/8edda87d-9552-4e11-a3c3-a726afb9da0a'
PM2009 = 'https://elections.gov.mv/files/950ed9f5-37fc-410a-b263-a57170de312f'

STATUS = [
    {"provision": "Art. 301 (ހ), (ށ)", "state": "spent",
     "by": "first presidential election under the Constitution held in October 2008; the term of the President elected began "
           "on 11 November 2008",
     "date": "2008-11-11", "source": PE2008,
     "basis": "own terms (first presidential election before 10 October 2008; the President elected to take the oath on "
              "11 November 2008); event confirmed by the Elections Commission's report on the Presidential Election "
              "2008 (" + PE2008 + "), which cites Art. 301 (ހ) and the term beginning 11 November 2008",
     "text": CONST},
    {"provision": "Art. 300 (ހ), (ށ)", "state": "spent",
     "by": "the President elected at the first presidential election under the Constitution began his term on 11 November 2008",
     "date": "2008-11-11", "source": PE2008,
     "basis": "own terms (the President and Cabinet in office at commencement continue until the President elected at "
              "the first presidential election takes office); event confirmed by the Elections Commission's report on "
              "the Presidential Election 2008 (" + PE2008 + ")",
     "text": CONST},
    {"provision": "Art. 296 (ހ)", "state": "spent",
     "by": "the date fixed for the first People's Majlis election (before 15 February 2009) has passed; the first "
           "election under the Constitution was held in 2009",
     "date": "2009-02-15", "source": PM2009,
     "basis": "own terms (first People's Majlis election to be held before 15 February 2009); date passed and event "
              "confirmed by the Elections Commission's report on the People's Majlis Election 2009 (" + PM2009 + ")",
     "text": CONST},
    {"provision": "Art. 296 (ށ)", "state": "spent",
     "by": "the date fixed for the first sitting of the first People's Majlis elected under the Constitution "
           "(1 March 2009) has passed",
     "date": "2009-03-01", "source": PM2009,
     "basis": "own terms (first sitting on 1 March 2009); date passed; the election it depends on confirmed by the "
              "Elections Commission's report on the People's Majlis Election 2009 (" + PM2009 + ")",
     "text": CONST},
]


def main():
    out = Path('constitution') / 'notes.json'
    out.write_text(json.dumps({"status": STATUS, "notes": []}, ensure_ascii=False, indent=2) + '\n',
                   encoding='utf-8', newline='\n')
    print(out, len(STATUS), 'status entries')


if __name__ == '__main__':
    main()
