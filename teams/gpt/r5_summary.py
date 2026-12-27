from r5_extra import *
if __name__=='__main__':
    query(('vari_stats',f"SELECT source_id,num_selected_g_fov FROM gaiadr4.vari_summary WHERE source_id IN ({','.join(sids)})"))
