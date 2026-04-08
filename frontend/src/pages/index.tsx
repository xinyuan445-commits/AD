import { history } from '@umijs/max';
import { useEffect } from 'react';

export default function IndexPage() {
  useEffect(() => {
    history.replace('/ad/users');
  }, []);
  return null;
}
