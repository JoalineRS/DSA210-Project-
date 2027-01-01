"""Extract the two countries and relevant dates from the official WB workbook."""
from pathlib import Path
import csv, sys
import openpyxl
ROOT=Path(__file__).resolve().parents[1]
def extract(workbook, destination):
    wb=openpyxl.load_workbook(workbook,read_only=True,data_only=True)
    out=[]
    for sheet,metric in [('hcpi_m','Headline'),('fcpi_m','Food')]:
        it=wb[sheet].values
        headers=next(it)
        dates=[(i,str(v)) for i,v in enumerate(headers) if isinstance(v,int) and 202107<=v<=202306]
        for row in it:
            if row[0] not in ('AGO','TUR'): continue
            for i,month in dates:
                value=row[i]
                if not isinstance(value,(int,float)) or value<=0:
                    raise ValueError(f'Missing/nonpositive CPI: {sheet}, {row[0]}, {month}')
                out.append(dict(country=row[0],metric=metric,month=month[:4]+'-'+month[4:],cpi=value))
    assert len(out)==96
    with open(destination,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['country','metric','month','cpi']);w.writeheader();w.writerows(out)
if __name__=='__main__':
    extract(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'data/raw/Inflation-data.xlsx',ROOT/'data/cpi.csv')
