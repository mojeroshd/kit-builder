"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.fitText = void 0;
const no_react_1 = require("remotion/no-react");
const measure_text_1 = require("../layouts/measure-text");
const sampleSize = 100;
/*
 * @description Calculates the font size needed to fit text into a specified width container.
 * @see [Documentation](https://remotion.dev/docs/layout-utils/fit-text)
 */
const fitText = ({ text, withinWidth, fontFamily, fontVariantNumeric, fontWeight, letterSpacing, validateFontIsLoaded, additionalStyles, textTransform, }) => {
    const estimate = (0, measure_text_1.measureText)({
        text,
        fontFamily,
        fontSize: sampleSize,
        fontWeight,
        fontVariantNumeric,
        letterSpacing,
        validateFontIsLoaded,
        textTransform,
        additionalStyles,
    });
    if (no_react_1.NoReactInternals.ENABLE_V5_BREAKING_CHANGES && estimate.width === 0) {
        throw new Error(`The width of the text ${JSON.stringify(text)} is 0, therefore a font size cannot be calculated. Pass a text with a width greater than 0.`);
    }
    return { fontSize: (withinWidth / estimate.width) * sampleSize };
};
exports.fitText = fitText;
