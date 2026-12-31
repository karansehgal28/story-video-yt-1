import sys,cv2,numpy as np
I=[cv2.imread(p) for p in sys.argv[2:]]; h=max(i.shape[0] for i in I); I=[cv2.resize(i,(int(i.shape[1]*h/i.shape[0]),h)) for i in I]; cv2.imwrite(sys.argv[1],np.hstack(I),[cv2.IMWRITE_JPEG_QUALITY,90])
