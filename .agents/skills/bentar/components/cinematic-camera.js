window.BentarCamera = {
  author(tl, world, shot) {
    const {start_s: start, camera: [first, ...rest]} = shot;
    const transform = ({x, y, scale}) => ({x, y, scale});
    tl.set(world, transform(first), start);
    let previous = first;
    for (const key of rest) {
      tl.fromTo(world, transform(previous), {
        ...transform(key), duration: key.at_s - previous.at_s, ease: 'power2.inOut', immediateRender: false,
      }, start + previous.at_s);
      previous = key;
    }
  },
};
