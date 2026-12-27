from r5_extra import *
def selected(k):
    query((k,f"SELECT * FROM gaiadr4.{k} WHERE source_id IN ({','.join(sids)})"))
if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool:
        a=pool.submit(query,('cols',"SELECT table_name,column_name FROM TAP_SCHEMA.columns WHERE table_name IN ('gaiadr4.nss_resolved_pair','gaiadr4.gaia_source_environment','gaiadr4.nss_multiplicity')"))
        list(pool.map(selected,['vari_eclipsing_binary','gaia_source_environment','nss_multiplicity','nss_non_linear_spectro','nss_resolved_pair']))
