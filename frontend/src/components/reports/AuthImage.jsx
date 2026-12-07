import { reportsApi } from '../../api';
import { useBlobUrl } from '../../hooks/useBlobUrl';
import Alert from '../ui/Alert';
import Spinner from '../ui/Spinner';

/** `index` selects an on-demand category heatmap; without it, the report's own image is shown. */
export default function AuthImage({ reportId, kind, index = null, alt }) {
  const { url, failed } = useBlobUrl(
    () => (index === null ? reportsApi.image(reportId, kind) : reportsApi.heatmapImage(reportId, index, kind)),
    [reportId, kind, index],
  );
  if (failed) return <Alert>Image unavailable.</Alert>;
  return url ? <img className="xray" src={url} alt={alt} /> : <Spinner />;
}
