from r5_companion import *
if __name__=='__main__':
    query(('parents',f"SELECT * FROM gaiadr4.gaia_source_environment WHERE parent_source_id IN ({','.join(sids)})"))
