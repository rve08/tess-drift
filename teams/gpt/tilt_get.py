from no_match import *
from no_link import get
sid='1855731952724491520'
if __name__=='__main__':
    while not pieces(11*2**59,12*2**59) and not Path('no_queue.csv').exists():time.sleep(5)
    get([sid],C/'tilt_rv','EPOCH_PARAMETERS_RVS_SINGLE')
    get([sid],C/'tilt_phot')

