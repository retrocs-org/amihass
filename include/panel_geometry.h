#ifndef AH_PANEL_GEOMETRY_H
#define AH_PANEL_GEOMETRY_H
/* Keep 16-pixel native gadgets disjoint; reserve the bottom button row. */
static int ah_panel_row_pitch(unsigned int count,int top,int available)
{int pitch;if(!count||count>12||top<0||available<0)return 0;for(pitch=20;pitch>=16;pitch-=2)if(top+(int)count*pitch+40<=available)return pitch;return 0;}
#endif
