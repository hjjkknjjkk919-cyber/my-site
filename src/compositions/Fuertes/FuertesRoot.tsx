import { Composition, Still } from "remotion";
import { ChannelAvatarES, ChannelBannerES } from "./Brand";
import { EllaAvatar, EllaBanner, EllaThumb } from "../Ella/Brand";
import { EllaEp1Hook, EP1_HOOK_FRAMES } from "../Ella/Ep1Hook";
import { EllaEp1HookNocturnal, EP1N_HOOK_FRAMES } from "../Ella/Ep1HookNocturnal";
import { EllaEp1Part2, EP1_PART2_FRAMES } from "../Ella/Ep1Part2";
import { EllaEp1Part3, EP1_PART3_FRAMES } from "../Ella/Ep1Part3";
import { EllaEp1Part4, EP1_PART4_FRAMES } from "../Ella/Ep1Part4";
import { P5, P6, P7, P8 } from "../Ella/Ep1Rest";
import { EllaEp1Full, EP1_FULL_FRAMES } from "../Ella/Ep1Full";
import { EllaEp1Thumb, EllaEp1Cover } from "../Ella/Ep1Brand";
import { FuertesHook, HOOK_FRAMES } from "./Hook";

/** Spanish channel «Grietas de Oro»: own entry (src/fuertes-entry.ts), no network fonts. */
export const FuertesRoot = () => (
  <>
    <Composition id="FuertesHook" component={FuertesHook} width={1920} height={1080} fps={30} durationInFrames={HOOK_FRAMES} />
    <Still id="ChannelAvatarES" component={ChannelAvatarES} width={800} height={800} />
    <Still id="ChannelBannerES" component={ChannelBannerES} width={2560} height={1440} />
    <Still id="EllaThumb" component={EllaThumb} width={1280} height={720} />
    <Still id="EllaAvatar" component={EllaAvatar} width={800} height={800} />
    <Still id="EllaBanner" component={EllaBanner} width={2560} height={1440} />
    <Composition id="EllaEp1Hook" component={EllaEp1Hook} width={1920} height={1080} fps={30} durationInFrames={EP1_HOOK_FRAMES} />
    <Composition id="EllaEp1HookNocturnal" component={EllaEp1HookNocturnal} width={1920} height={1080} fps={30} durationInFrames={EP1N_HOOK_FRAMES} />
    <Composition id="EllaEp1Part2" component={EllaEp1Part2} width={1920} height={1080} fps={30} durationInFrames={EP1_PART2_FRAMES} />
    <Composition id="EllaEp1Part3" component={EllaEp1Part3} width={1920} height={1080} fps={30} durationInFrames={EP1_PART3_FRAMES} />
    <Composition id="EllaEp1Part4" component={EllaEp1Part4} width={1920} height={1080} fps={30} durationInFrames={EP1_PART4_FRAMES} />
    <Composition id="EllaEp1Part5" component={P5.Comp} width={1920} height={1080} fps={30} durationInFrames={P5.frames} />
    <Composition id="EllaEp1Part6" component={P6.Comp} width={1920} height={1080} fps={30} durationInFrames={P6.frames} />
    <Composition id="EllaEp1Part7" component={P7.Comp} width={1920} height={1080} fps={30} durationInFrames={P7.frames} />
    <Composition id="EllaEp1Part8" component={P8.Comp} width={1920} height={1080} fps={30} durationInFrames={P8.frames} />
    <Composition id="EllaEp1Full" component={EllaEp1Full} width={1920} height={1080} fps={30} durationInFrames={EP1_FULL_FRAMES} />
    <Still id="EllaEp1Thumb" component={EllaEp1Thumb} width={1280} height={720} />
    <Still id="EllaEp1Cover" component={EllaEp1Cover} width={1080} height={1920} />
  </>
);
